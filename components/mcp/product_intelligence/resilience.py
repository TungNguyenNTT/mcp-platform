"""
Resilience and error handling components for Product Intelligence service.

This module provides circuit breakers, rate limiting, retry mechanisms,
and structured error handling for the Product Intelligence MCP server.
"""

import asyncio
import logging
import time
from datetime import datetime, timezone, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Type, Union

import structlog
from circuitbreaker import CircuitBreaker, CircuitBreakerError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
    after_log,
)

logger = structlog.get_logger(__name__)


class ErrorSeverity(Enum):
    """Error severity levels for structured error handling."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(Enum):
    """Error categories for structured error handling."""
    VALIDATION = "validation"
    DATABASE = "database"
    CACHE = "cache"
    EXTERNAL_API = "external_api"
    BUSINESS_LOGIC = "business_logic"
    SYSTEM = "system"
    NETWORK = "network"
    TIMEOUT = "timeout"


class ProductIntelligenceError(Exception):
    """Base exception for Product Intelligence service errors."""
    
    def __init__(
        self,
        message: str,
        error_code: str,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        category: ErrorCategory = ErrorCategory.BUSINESS_LOGIC,
        details: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
        retryable: bool = True,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.severity = severity
        self.category = category
        self.details = details or {}
        self.correlation_id = correlation_id
        self.retryable = retryable
        self.timestamp = datetime.now(timezone.utc).isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary for structured logging."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "severity": self.severity.value,
            "category": self.category.value,
            "details": self.details,
            "correlation_id": self.correlation_id,
            "retryable": self.retryable,
            "timestamp": self.timestamp,
        }


class ValidationError(ProductIntelligenceError):
    """Validation error for invalid input data."""
    
    def __init__(self, message: str, field: str, value: Any, correlation_id: Optional[str] = None):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            severity=ErrorSeverity.LOW,
            category=ErrorCategory.VALIDATION,
            details={"field": field, "value": str(value)},
            correlation_id=correlation_id,
            retryable=False,
        )


class DatabaseError(ProductIntelligenceError):
    """Database operation error."""
    
    def __init__(
        self,
        message: str,
        operation: str,
        table: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.DATABASE,
            details={"operation": operation, "table": table},
            correlation_id=correlation_id,
            retryable=True,
        )


class CacheError(ProductIntelligenceError):
    """Cache operation error."""
    
    def __init__(
        self,
        message: str,
        operation: str,
        key: Optional[str] = None,
        correlation_id: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            error_code="CACHE_ERROR",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.CACHE,
            details={"operation": operation, "key": key},
            correlation_id=correlation_id,
            retryable=True,
        )


class ExternalAPIError(ProductIntelligenceError):
    """External API call error."""
    
    def __init__(
        self,
        message: str,
        service: str,
        endpoint: Optional[str] = None,
        status_code: Optional[int] = None,
        correlation_id: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            error_code="EXTERNAL_API_ERROR",
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.EXTERNAL_API,
            details={
                "service": service,
                "endpoint": endpoint,
                "status_code": status_code,
            },
            correlation_id=correlation_id,
            retryable=True,
        )


class RateLimitError(ProductIntelligenceError):
    """Rate limiting error."""
    
    def __init__(
        self,
        message: str,
        limit: int,
        window_seconds: int,
        correlation_id: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            error_code="RATE_LIMIT_ERROR",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM,
            details={
                "limit": limit,
                "window_seconds": window_seconds,
                "retry_after": window_seconds,
            },
            correlation_id=correlation_id,
            retryable=True,
        )


class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        expected_exception: Type[Exception] = Exception,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception


class DatabaseCircuitBreaker:
    """Circuit breaker for database operations."""
    
    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=config.failure_threshold,
            recovery_timeout=config.recovery_timeout,
            expected_exception=config.expected_exception,
        )
        self.logger = logger.bind(component="database_circuit_breaker")
    
    def __call__(self, func: Callable) -> Callable:
        """Decorator for circuit breaker functionality."""
        def wrapper(*args, **kwargs):
            try:
                return self.circuit_breaker.call(func, *args, **kwargs)
            except CircuitBreakerError as e:
                self.logger.error(
                    "Circuit breaker opened for database operation",
                    function=func.__name__,
                    error=str(e),
                )
                raise DatabaseError(
                    message="Database circuit breaker is open",
                    operation=func.__name__,
                    correlation_id=kwargs.get("correlation_id"),
                )
        return wrapper


class RateLimiter:
    """Rate limiter using sliding window algorithm."""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: List[float] = []
        self.lock = asyncio.Lock()
        self.logger = logger.bind(component="rate_limiter")
    
    async def acquire(self, correlation_id: Optional[str] = None) -> bool:
        """Acquire permission to make a request."""
        async with self.lock:
            now = time.time()
            # Remove old requests outside the window
            self.requests = [req_time for req_time in self.requests if now - req_time < self.window_seconds]
            
            if len(self.requests) >= self.max_requests:
                self.logger.warning(
                    "Rate limit exceeded",
                    current_requests=len(self.requests),
                    max_requests=self.max_requests,
                    window_seconds=self.window_seconds,
                    correlation_id=correlation_id,
                )
                raise RateLimitError(
                    message=f"Rate limit exceeded: {self.max_requests} requests per {self.window_seconds} seconds",
                    limit=self.max_requests,
                    window_seconds=self.window_seconds,
                    correlation_id=correlation_id,
                )
            
            self.requests.append(now)
            return True


class RetryConfig:
    """Configuration for retry mechanisms."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter


def create_retry_decorator(config: RetryConfig) -> Callable:
    """Create a retry decorator with the specified configuration."""
    return retry(
        stop=stop_after_attempt(config.max_attempts),
        wait=wait_exponential(
            multiplier=config.base_delay,
            min=config.base_delay,
            max=config.max_delay,
            exp_base=config.exponential_base,
        ),
        retry=retry_if_exception_type((DatabaseError, CacheError, ExternalAPIError)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        after=after_log(logger, logging.INFO),
    )


class ErrorHandler:
    """Centralized error handling and logging."""
    
    def __init__(self):
        self.logger = logger.bind(component="error_handler")
        self.error_counts: Dict[str, int] = {}
        self.last_reset = time.time()
    
    def handle_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Handle and log an error with structured information."""
        context = context or {}
        
        # Create structured error information
        if isinstance(error, ProductIntelligenceError):
            error_info = error.to_dict()
        else:
            error_info = {
                "error_type": error.__class__.__name__,
                "message": str(error),
                "error_code": "UNKNOWN_ERROR",
                "severity": ErrorSeverity.HIGH.value,
                "category": ErrorCategory.SYSTEM.value,
                "details": {"original_error": str(error)},
                "correlation_id": correlation_id,
                "retryable": True,
                "timestamp": datetime.utcnow().isoformat(),
            }
        
        # Add context information
        error_info["context"] = context
        
        # Log the error
        log_level = self._get_log_level(error_info["severity"])
        self.logger.log(
            log_level,
            "Error occurred",
            **error_info,
        )
        
        # Track error counts
        self._track_error(error_info["error_code"])
        
        return error_info
    
    def _get_log_level(self, severity: str) -> int:
        """Get log level based on error severity."""
        severity_map = {
            ErrorSeverity.LOW.value: logging.INFO,
            ErrorSeverity.MEDIUM.value: logging.WARNING,
            ErrorSeverity.HIGH.value: logging.ERROR,
            ErrorSeverity.CRITICAL.value: logging.CRITICAL,
        }
        return severity_map.get(severity, logging.ERROR)
    
    def _track_error(self, error_code: str):
        """Track error counts for monitoring."""
        self.error_counts[error_code] = self.error_counts.get(error_code, 0) + 1
        
        # Reset counts every hour
        if time.time() - self.last_reset > 3600:
            self.error_counts.clear()
            self.last_reset = time.time()
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics for monitoring."""
        return {
            "error_counts": self.error_counts.copy(),
            "total_errors": sum(self.error_counts.values()),
            "last_reset": self.last_reset,
        }


class GracefulDegradation:
    """Handles graceful degradation when services are unavailable."""
    
    def __init__(self):
        self.logger = logger.bind(component="graceful_degradation")
        self.degradation_modes: Dict[str, bool] = {}
    
    async def with_fallback(
        self,
        primary_func: Callable,
        fallback_func: Callable,
        service_name: str,
        correlation_id: Optional[str] = None,
    ) -> Any:
        """Execute primary function with fallback if it fails."""
        try:
            return await primary_func()
        except Exception as e:
            self.logger.warning(
                "Primary service failed, using fallback",
                service=service_name,
                error=str(e),
                correlation_id=correlation_id,
            )
            self.degradation_modes[service_name] = True
            return await fallback_func()
    
    def is_degraded(self, service_name: str) -> bool:
        """Check if a service is in degraded mode."""
        return self.degradation_modes.get(service_name, False)
    
    def reset_degradation(self, service_name: str):
        """Reset degradation mode for a service."""
        self.degradation_modes.pop(service_name, None)
        self.logger.info("Service degradation reset", service=service_name)


class ResilienceManager:
    """Central manager for all resilience components."""
    
    def __init__(
        self,
        rate_limit_config: Optional[Dict[str, int]] = None,
        retry_config: Optional[RetryConfig] = None,
        circuit_breaker_config: Optional[CircuitBreakerConfig] = None,
    ):
        # Rate limiting
        rate_config = rate_limit_config or {"max_requests": 100, "window_seconds": 60}
        self.rate_limiter = RateLimiter(**rate_config)
        
        # Retry mechanism
        self.retry_config = retry_config or RetryConfig()
        self.retry_decorator = create_retry_decorator(self.retry_config)
        
        # Circuit breaker
        cb_config = circuit_breaker_config or CircuitBreakerConfig()
        self.database_circuit_breaker = DatabaseCircuitBreaker(cb_config)
        
        # Error handling
        self.error_handler = ErrorHandler()
        
        # Graceful degradation
        self.graceful_degradation = GracefulDegradation()
        
        self.logger = logger.bind(component="resilience_manager")
    
    async def execute_with_resilience(
        self,
        func: Callable,
        service_name: str,
        correlation_id: Optional[str] = None,
        use_rate_limiting: bool = True,
        use_retry: bool = True,
        use_circuit_breaker: bool = False,
        fallback_func: Optional[Callable] = None,
    ) -> Any:
        """Execute a function with all resilience mechanisms."""
        try:
            # Rate limiting
            if use_rate_limiting:
                await self.rate_limiter.acquire(correlation_id)
            
            # Circuit breaker (for database operations)
            if use_circuit_breaker:
                func = self.database_circuit_breaker(func)
            
            # Retry mechanism
            if use_retry:
                func = self.retry_decorator(func)
            
            # Execute with graceful degradation
            if fallback_func:
                return await self.graceful_degradation.with_fallback(
                    func, fallback_func, service_name, correlation_id
                )
            else:
                return await func()
                
        except Exception as e:
            # Handle and log the error
            error_info = self.error_handler.handle_error(
                e, {"service": service_name}, correlation_id
            )
            
            # Re-raise the error
            raise
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of all resilience components."""
        return {
            "rate_limiter": {
                "max_requests": self.rate_limiter.max_requests,
                "window_seconds": self.rate_limiter.window_seconds,
                "current_requests": len(self.rate_limiter.requests),
            },
            "circuit_breaker": {
                "failure_threshold": self.database_circuit_breaker.config.failure_threshold,
                "recovery_timeout": self.database_circuit_breaker.config.recovery_timeout,
                "state": self.database_circuit_breaker.circuit_breaker.current_state,
            },
            "error_stats": self.error_handler.get_error_stats(),
            "degradation_modes": self.graceful_degradation.degradation_modes.copy(),
        }
