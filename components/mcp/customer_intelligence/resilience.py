"""
Resilience and error handling components for Customer Intelligence service.

This module provides circuit breakers, rate limiting, retry mechanisms,
and structured error handling for the Customer Intelligence MCP server.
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
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    DATABASE = "database"
    CACHE = "cache"
    NETWORK = "network"
    BUSINESS_LOGIC = "business_logic"
    SYSTEM = "system"
    PRIVACY = "privacy"


class CustomerIntelligenceError(Exception):
    """Base exception for Customer Intelligence errors."""
    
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
        self.timestamp = datetime.utcnow().isoformat()
    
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


class ValidationError(CustomerIntelligenceError):
    """Validation error for customer data."""
    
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


class CustomerNotFoundError(CustomerIntelligenceError):
    """Customer not found error."""
    
    def __init__(self, customer_id: str, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Customer with ID '{customer_id}' not found",
            error_code="CUSTOMER_NOT_FOUND",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.BUSINESS_LOGIC,
            details={"customer_id": customer_id},
            correlation_id=correlation_id,
            retryable=False,
        )


class DatabaseError(CustomerIntelligenceError):
    """Database operation error."""
    
    def __init__(self, operation: str, error: Exception, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Database operation '{operation}' failed: {str(error)}",
            error_code="DATABASE_ERROR",
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.DATABASE,
            details={"operation": operation, "original_error": str(error)},
            correlation_id=correlation_id,
            retryable=True,
        )


class CacheError(CustomerIntelligenceError):
    """Cache operation error."""
    
    def __init__(self, operation: str, error: Exception, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Cache operation '{operation}' failed: {str(error)}",
            error_code="CACHE_ERROR",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.CACHE,
            details={"operation": operation, "original_error": str(error)},
            correlation_id=correlation_id,
            retryable=True,
        )


class PrivacyViolationError(CustomerIntelligenceError):
    """Privacy violation error for customer data."""
    
    def __init__(self, operation: str, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Privacy violation in operation '{operation}'",
            error_code="PRIVACY_VIOLATION",
            severity=ErrorSeverity.CRITICAL,
            category=ErrorCategory.PRIVACY,
            details={"operation": operation},
            correlation_id=correlation_id,
            retryable=False,
        )


class RateLimitError(CustomerIntelligenceError):
    """Rate limit exceeded error."""
    
    def __init__(self, limit: int, window: int, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Rate limit exceeded: {limit} requests per {window} seconds",
            error_code="RATE_LIMIT_EXCEEDED",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM,
            details={"limit": limit, "window": window},
            correlation_id=correlation_id,
            retryable=True,
        )


class RetryConfig:
    """Configuration for retry mechanisms."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 10.0,
        exponential_base: float = 2.0,
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base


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


class RateLimiter:
    """Rate limiter for API calls."""
    
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, List[float]] = {}
        self.logger = logger.bind(component="rate_limiter")
    
    async def acquire(self, key: str = "default") -> None:
        """Acquire permission to make a request."""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        if key in self.requests:
            self.requests[key] = [req_time for req_time in self.requests[key] if req_time > window_start]
        else:
            self.requests[key] = []
        
        # Check if limit exceeded
        if len(self.requests[key]) >= self.max_requests:
            self.logger.warning("Rate limit exceeded", key=key, limit=self.max_requests)
            raise RateLimitError(self.max_requests, self.window_seconds)
        
        # Add current request
        self.requests[key].append(now)


class GracefulDegradation:
    """Graceful degradation handler."""
    
    def __init__(self):
        self.logger = logger.bind(component="graceful_degradation")
    
    async def with_fallback(
        self,
        primary_func: Callable,
        fallback_func: Callable,
        service_name: str,
        correlation_id: Optional[str] = None,
    ) -> Any:
        """Execute primary function with fallback on failure."""
        try:
            return await primary_func()
        except Exception as e:
            self.logger.warning(
                "Primary function failed, using fallback",
                service=service_name,
                error=str(e),
                correlation_id=correlation_id,
            )
            try:
                return await fallback_func()
            except Exception as fallback_error:
                self.logger.error(
                    "Fallback function also failed",
                    service=service_name,
                    error=str(fallback_error),
                    correlation_id=correlation_id,
                )
                raise


def create_retry_decorator(config: RetryConfig) -> Callable:
    """Create a retry decorator with the given configuration."""
    return retry(
        stop=stop_after_attempt(config.max_attempts),
        wait=wait_exponential(
            multiplier=config.base_delay,
            max=config.max_delay,
            exp_base=config.exponential_base,
        ),
        retry=retry_if_exception_type((DatabaseError, CacheError, NetworkError)),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        after=after_log(logger, logging.INFO),
    )


class NetworkError(CustomerIntelligenceError):
    """Network operation error."""
    
    def __init__(self, operation: str, error: Exception, correlation_id: Optional[str] = None):
        super().__init__(
            message=f"Network operation '{operation}' failed: {str(error)}",
            error_code="NETWORK_ERROR",
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.NETWORK,
            details={"operation": operation, "original_error": str(error)},
            correlation_id=correlation_id,
            retryable=True,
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
        if isinstance(error, CustomerIntelligenceError):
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
        """Get log level based on severity."""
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
        """Get error statistics."""
        return {
            "total_errors": sum(self.error_counts.values()),
            "error_counts": self.error_counts.copy(),
            "error_types": len(self.error_counts)
        }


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
        self.rate_limiter = RateLimiter(
            max_requests=rate_config["max_requests"],
            window_seconds=rate_config["window_seconds"],
        )
        
        # Retry configuration
        self.retry_config = retry_config or RetryConfig()
        self.retry_decorator = create_retry_decorator(self.retry_config)
        
        # Circuit breaker configuration
        cb_config = circuit_breaker_config or CircuitBreakerConfig()
        self.database_circuit_breaker = CircuitBreaker(
            failure_threshold=cb_config.failure_threshold,
            recovery_timeout=cb_config.recovery_timeout,
            expected_exception=cb_config.expected_exception,
        )
        
        # Graceful degradation
        self.graceful_degradation = GracefulDegradation()
        
        # Error handling
        self.error_handler = ErrorHandler()
        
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
                "status": "healthy",
                "config": {
                    "max_requests": self.rate_limiter.max_requests,
                    "window_seconds": self.rate_limiter.window_seconds,
                }
            },
            "circuit_breaker": {
                "status": "healthy" if not self.database_circuit_breaker.opened else "open",
                "failure_count": self.database_circuit_breaker.failure_count,
                "state": "open" if self.database_circuit_breaker.opened else "closed",
            },
            "error_handler": self.error_handler.get_error_stats(),
        }
