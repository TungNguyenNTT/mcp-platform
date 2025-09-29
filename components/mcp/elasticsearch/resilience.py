"""
Resilience Components for Elasticsearch MCP

Handles error handling, retry logic, circuit breakers, and resilience patterns.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union, Callable
from enum import Enum

import structlog
from tenacity import (
    retry, stop_after_attempt, wait_exponential, 
    retry_if_exception_type, before_sleep_log
)

logger = structlog.get_logger(__name__)


class ErrorType(Enum):
    """Error types for classification."""
    VALIDATION_ERROR = "validation_error"
    DATABASE_ERROR = "database_error"
    CACHE_ERROR = "cache_error"
    ELASTICSEARCH_ERROR = "elasticsearch_error"
    NETWORK_ERROR = "network_error"
    TIMEOUT_ERROR = "timeout_error"
    AUTHENTICATION_ERROR = "authentication_error"
    RATE_LIMIT_ERROR = "rate_limit_error"
    UNKNOWN_ERROR = "unknown_error"


class ElasticsearchError(Exception):
    """Base exception for Elasticsearch operations."""
    
    def __init__(self, message: str, error_type: ErrorType = ErrorType.ELASTICSEARCH_ERROR, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.error_type = error_type
        self.details = details or {}
        self.timestamp = datetime.utcnow()


class ValidationError(ElasticsearchError):
    """Validation error for input data."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, ErrorType.VALIDATION_ERROR, details)


class DatabaseError(ElasticsearchError):
    """Database operation error."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, ErrorType.DATABASE_ERROR, details)


class CacheError(ElasticsearchError):
    """Cache operation error."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, ErrorType.CACHE_ERROR, details)


class RetryConfig:
    """Configuration for retry behavior."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_multiplier: float = 2.0,
        jitter: bool = True
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_multiplier = exponential_multiplier
        self.jitter = jitter


class CircuitBreakerConfig:
    """Configuration for circuit breaker behavior."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        expected_exception: type = Exception
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception


class CircuitBreaker:
    """Circuit breaker implementation for resilience."""
    
    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open
        self.logger = logger.bind(component="circuit_breaker")
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == "open":
            if self._should_attempt_reset():
                self.state = "half-open"
                self.logger.info("Circuit breaker transitioning to half-open state")
            else:
                raise ElasticsearchError(
                    "Circuit breaker is open - service unavailable",
                    ErrorType.ELASTICSEARCH_ERROR,
                    {"state": self.state, "failure_count": self.failure_count}
                )
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
            
        except self.config.expected_exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        """Check if circuit breaker should attempt reset."""
        if self.last_failure_time is None:
            return True
        
        time_since_failure = datetime.utcnow() - self.last_failure_time
        return time_since_failure.total_seconds() >= self.config.recovery_timeout
    
    def _on_success(self):
        """Handle successful operation."""
        self.failure_count = 0
        if self.state == "half-open":
            self.state = "closed"
            self.logger.info("Circuit breaker reset to closed state")
    
    def _on_failure(self):
        """Handle failed operation."""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        
        if self.failure_count >= self.config.failure_threshold:
            self.state = "open"
            self.logger.warning(
                "Circuit breaker opened due to failures",
                failure_count=self.failure_count,
                threshold=self.config.failure_threshold
            )


class ErrorHandler:
    """Centralized error handling and classification."""
    
    def __init__(self):
        self.logger = logger.bind(component="error_handler")
    
    def classify_error(self, error: Exception) -> ErrorType:
        """Classify error type based on exception."""
        error_name = type(error).__name__.lower()
        error_message = str(error).lower()
        
        if "validation" in error_name or "value" in error_message:
            return ErrorType.VALIDATION_ERROR
        elif "database" in error_name or "sql" in error_message:
            return ErrorType.DATABASE_ERROR
        elif "cache" in error_name or "redis" in error_message:
            return ErrorType.CACHE_ERROR
        elif "elasticsearch" in error_name or "es" in error_message:
            return ErrorType.ELASTICSEARCH_ERROR
        elif "network" in error_name or "connection" in error_message:
            return ErrorType.NETWORK_ERROR
        elif "timeout" in error_name or "timed out" in error_message:
            return ErrorType.TIMEOUT_ERROR
        elif "auth" in error_name or "permission" in error_message:
            return ErrorType.AUTHENTICATION_ERROR
        elif "rate" in error_name or "limit" in error_message:
            return ErrorType.RATE_LIMIT_ERROR
        else:
            return ErrorType.UNKNOWN_ERROR
    
    def handle_error(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> ElasticsearchError:
        """Handle and transform error into ElasticsearchError."""
        error_type = self.classify_error(error)
        context = context or {}
        
        # Log the error
        self.logger.error(
            "Error handled",
            error_type=error_type.value,
            error_message=str(error),
            context=context
        )
        
        # Create structured error response
        if isinstance(error, ElasticsearchError):
            return error
        else:
            return ElasticsearchError(
                message=str(error),
                error_type=error_type,
                details={
                    "original_error": type(error).__name__,
                    "context": context
                }
            )
    
    def get_error_response(self, error: ElasticsearchError) -> Dict[str, Any]:
        """Get structured error response."""
        return {
            "error": {
                "code": error.error_type.value.upper(),
                "message": str(error),
                "details": error.details,
                "timestamp": error.timestamp.isoformat(),
                "type": error.error_type.value
            }
        }


class ResilienceManager:
    """Manages resilience patterns and configurations."""
    
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.retry_configs: Dict[str, RetryConfig] = {}
        self.error_handler = ErrorHandler()
        self.logger = logger.bind(component="resilience_manager")
        
        # Default configurations
        self._setup_default_configs()
    
    def _setup_default_configs(self):
        """Setup default resilience configurations."""
        # Default retry config
        self.retry_configs["default"] = RetryConfig(
            max_attempts=3,
            base_delay=1.0,
            max_delay=30.0
        )
        
        # Elasticsearch specific retry config
        self.retry_configs["elasticsearch"] = RetryConfig(
            max_attempts=5,
            base_delay=2.0,
            max_delay=60.0
        )
        
        # Database specific retry config
        self.retry_configs["database"] = RetryConfig(
            max_attempts=3,
            base_delay=1.0,
            max_delay=10.0
        )
        
        # Default circuit breaker config
        self.circuit_breakers["default"] = CircuitBreaker(
            CircuitBreakerConfig(
                failure_threshold=5,
                recovery_timeout=60
            )
        )
        
        # Elasticsearch specific circuit breaker
        self.circuit_breakers["elasticsearch"] = CircuitBreaker(
            CircuitBreakerConfig(
                failure_threshold=3,
                recovery_timeout=120,
                expected_exception=ElasticsearchError
            )
        )
    
    def get_retry_decorator(self, config_name: str = "default") -> Callable:
        """Get retry decorator with specified configuration."""
        config = self.retry_configs.get(config_name, self.retry_configs["default"])
        
        return retry(
            stop=stop_after_attempt(config.max_attempts),
            wait=wait_exponential(
                multiplier=config.exponential_multiplier,
                min=config.base_delay,
                max=config.max_delay
            ),
            retry=retry_if_exception_type((ElasticsearchError, ConnectionError, TimeoutError)),
            before_sleep=before_sleep_log(self.logger, logging.WARNING),
            reraise=True
        )
    
    def get_circuit_breaker(self, name: str = "default") -> CircuitBreaker:
        """Get circuit breaker instance."""
        return self.circuit_breakers.get(name, self.circuit_breakers["default"])
    
    async def execute_with_resilience(
        self,
        func: Callable,
        *args,
        retry_config: str = "default",
        circuit_breaker: str = "default",
        **kwargs
    ) -> Any:
        """Execute function with full resilience patterns."""
        try:
            # Get circuit breaker
            cb = self.get_circuit_breaker(circuit_breaker)
            
            # Execute with circuit breaker protection
            return await cb.call(func, *args, **kwargs)
            
        except Exception as e:
            # Handle and transform error
            elasticsearch_error = self.error_handler.handle_error(e, {
                "function": func.__name__,
                "retry_config": retry_config,
                "circuit_breaker": circuit_breaker
            })
            
            # Return structured error response
            return self.error_handler.get_error_response(elasticsearch_error)
    
    def add_circuit_breaker(self, name: str, config: CircuitBreakerConfig):
        """Add custom circuit breaker configuration."""
        self.circuit_breakers[name] = CircuitBreaker(config)
        self.logger.info("Circuit breaker added", name=name)
    
    def add_retry_config(self, name: str, config: RetryConfig):
        """Add custom retry configuration."""
        self.retry_configs[name] = config
        self.logger.info("Retry config added", name=name)
    
    def get_resilience_status(self) -> Dict[str, Any]:
        """Get status of all resilience components."""
        circuit_breaker_status = {}
        for name, cb in self.circuit_breakers.items():
            circuit_breaker_status[name] = {
                "state": cb.state,
                "failure_count": cb.failure_count,
                "last_failure_time": cb.last_failure_time.isoformat() if cb.last_failure_time else None
            }
        
        return {
            "circuit_breakers": circuit_breaker_status,
            "retry_configs": list(self.retry_configs.keys()),
            "timestamp": datetime.utcnow().isoformat()
        }
