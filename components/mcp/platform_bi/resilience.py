"""
Platform BI Resilience and Error Handling

This module provides resilience patterns, error handling, and fault tolerance
for the Platform BI MCP server.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional, Type, Union
from enum import Enum
from dataclasses import dataclass
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Circuit is open, requests fail fast
    HALF_OPEN = "half_open"  # Testing if service is back


class RetryStrategy(Enum):
    """Retry strategies."""
    FIXED = "fixed"
    EXPONENTIAL = "exponential"
    LINEAR = "linear"


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration."""
    failure_threshold: int = 5
    recovery_timeout: int = 60
    expected_exception: Type[Exception] = Exception
    name: str = "default"


@dataclass
class RetryConfig:
    """Retry configuration."""
    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    strategy: RetryStrategy = RetryStrategy.EXPONENTIAL
    jitter: bool = True


@dataclass
class RateLimitConfig:
    """Rate limit configuration."""
    requests_per_minute: int = 100
    burst_size: int = 10
    window_size: int = 60


class CircuitBreaker:
    """Circuit breaker implementation."""
    
    def __init__(self, config: CircuitBreakerConfig):
        """Initialize circuit breaker."""
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.success_count = 0
        self.logger = logging.getLogger(__name__)
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
            else:
                raise Exception(f"Circuit breaker {self.config.name} is OPEN")
        
        try:
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            self._on_success()
            return result
        except self.config.expected_exception as e:
            self._on_failure()
            raise e
    
    def _should_attempt_reset(self) -> bool:
        """Check if circuit should attempt reset."""
        if self.last_failure_time is None:
            return True
        
        time_since_failure = time.time() - self.last_failure_time
        return time_since_failure >= self.config.recovery_timeout
    
    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= 2:  # Require 2 successes to close
                self.state = CircuitState.CLOSED
                self.logger.info(f"Circuit breaker {self.config.name} closed")
    
    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            self.logger.warning(f"Circuit breaker {self.config.name} opened")
    
    def get_state(self) -> Dict[str, Any]:
        """Get circuit breaker state."""
        return {
            "name": self.config.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "last_failure_time": self.last_failure_time
        }


class RetryHandler:
    """Retry handler with various strategies."""
    
    def __init__(self, config: RetryConfig):
        """Initialize retry handler."""
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with retry logic."""
        last_exception = None
        
        for attempt in range(self.config.max_attempts):
            try:
                result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
                if attempt > 0:
                    self.logger.info(f"Function succeeded on attempt {attempt + 1}")
                return result
            except Exception as e:
                last_exception = e
                
                if attempt == self.config.max_attempts - 1:
                    self.logger.error(f"Function failed after {self.config.max_attempts} attempts")
                    raise e
                
                delay = self._calculate_delay(attempt)
                self.logger.warning(f"Function failed on attempt {attempt + 1}, retrying in {delay:.2f}s: {e}")
                await asyncio.sleep(delay)
        
        raise last_exception
    
    def _calculate_delay(self, attempt: int) -> float:
        """Calculate delay for retry attempt."""
        if self.config.strategy == RetryStrategy.FIXED:
            delay = self.config.base_delay
        elif self.config.strategy == RetryStrategy.LINEAR:
            delay = self.config.base_delay * (attempt + 1)
        elif self.config.strategy == RetryStrategy.EXPONENTIAL:
            delay = self.config.base_delay * (2 ** attempt)
        else:
            delay = self.config.base_delay
        
        # Apply jitter
        if self.config.jitter:
            import random
            delay *= (0.5 + random.random() * 0.5)
        
        return min(delay, self.config.max_delay)


class RateLimiter:
    """Rate limiter implementation."""
    
    def __init__(self, config: RateLimitConfig):
        """Initialize rate limiter."""
        self.config = config
        self.requests = []
        self.logger = logging.getLogger(__name__)
    
    async def acquire(self) -> bool:
        """Acquire permission to make a request."""
        now = time.time()
        
        # Remove old requests outside the window
        self.requests = [req_time for req_time in self.requests if now - req_time < self.config.window_size]
        
        # Check if we can make a request
        if len(self.requests) < self.config.requests_per_minute:
            self.requests.append(now)
            return True
        
        # Check burst allowance
        recent_requests = [req_time for req_time in self.requests if now - req_time < 1]  # Last second
        if len(recent_requests) < self.config.burst_size:
            self.requests.append(now)
            return True
        
        self.logger.warning("Rate limit exceeded")
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiter statistics."""
        now = time.time()
        recent_requests = [req_time for req_time in self.requests if now - req_time < self.config.window_size]
        
        return {
            "requests_in_window": len(recent_requests),
            "max_requests_per_minute": self.config.requests_per_minute,
            "burst_size": self.config.burst_size,
            "window_size": self.config.window_size
        }


class TimeoutHandler:
    """Timeout handler for operations."""
    
    def __init__(self, timeout: float):
        """Initialize timeout handler."""
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with timeout."""
        try:
            result = await asyncio.wait_for(
                func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs),
                timeout=self.timeout
            )
            return result
        except asyncio.TimeoutError:
            self.logger.error(f"Function timed out after {self.timeout}s")
            raise Exception(f"Operation timed out after {self.timeout}s")


class Bulkhead:
    """Bulkhead pattern for resource isolation."""
    
    def __init__(self, max_concurrent: int, name: str = "default"):
        """Initialize bulkhead."""
        self.max_concurrent = max_concurrent
        self.name = name
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.active_operations = 0
        self.logger = logging.getLogger(__name__)
    
    @asynccontextmanager
    async def acquire(self):
        """Acquire bulkhead resource."""
        await self.semaphore.acquire()
        self.active_operations += 1
        self.logger.debug(f"Bulkhead {self.name}: acquired (active: {self.active_operations})")
        
        try:
            yield
        finally:
            self.semaphore.release()
            self.active_operations -= 1
            self.logger.debug(f"Bulkhead {self.name}: released (active: {self.active_operations})")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bulkhead statistics."""
        return {
            "name": self.name,
            "max_concurrent": self.max_concurrent,
            "active_operations": self.active_operations,
            "available_slots": self.semaphore._value
        }


class ErrorHandler:
    """Centralized error handling."""
    
    def __init__(self):
        """Initialize error handler."""
        self.error_counts = {}
        self.error_handlers = {}
        self.logger = logging.getLogger(__name__)
    
    def register_handler(self, exception_type: Type[Exception], handler: Callable):
        """Register error handler for specific exception type."""
        self.error_handlers[exception_type] = handler
        self.logger.info(f"Registered error handler for {exception_type.__name__}")
    
    def handle_error(self, error: Exception, context: Optional[Dict[str, Any]] = None) -> Any:
        """Handle error with registered handlers."""
        error_type = type(error)
        error_key = f"{error_type.__module__}.{error_type.__name__}"
        
        # Increment error count
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        # Log error
        self.logger.error(f"Error occurred: {error}", exc_info=True, extra=context or {})
        
        # Find appropriate handler
        for exception_type, handler in self.error_handlers.items():
            if isinstance(error, exception_type):
                try:
                    return handler(error, context)
                except Exception as handler_error:
                    self.logger.error(f"Error handler failed: {handler_error}")
        
        # Default error response
        return {
            "error": {
                "type": error_type.__name__,
                "message": str(error),
                "timestamp": datetime.utcnow().isoformat(),
                "context": context or {}
            }
        }
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics."""
        total_errors = sum(self.error_counts.values())
        return {
            "total_errors": total_errors,
            "error_counts": self.error_counts.copy(),
            "error_types": len(self.error_counts)
        }


class ResilienceManager:
    """Main resilience manager for Platform BI."""
    
    def __init__(self):
        """Initialize resilience manager."""
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.retry_handlers: Dict[str, RetryHandler] = {}
        self.rate_limiters: Dict[str, RateLimiter] = {}
        self.timeout_handlers: Dict[str, TimeoutHandler] = {}
        self.bulkheads: Dict[str, Bulkhead] = {}
        self.error_handler = ErrorHandler()
        self.logger = logging.getLogger(__name__)
        
        # Register default error handlers
        self._register_default_error_handlers()
    
    def _register_default_error_handlers(self):
        """Register default error handlers."""
        
        def database_error_handler(error: Exception, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
            """Handle database errors."""
            return {
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Database operation failed",
                    "details": str(error),
                    "timestamp": datetime.utcnow().isoformat(),
                    "context": context or {}
                }
            }
        
        def network_error_handler(error: Exception, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
            """Handle network errors."""
            return {
                "error": {
                    "code": "NETWORK_ERROR",
                    "message": "Network operation failed",
                    "details": str(error),
                    "timestamp": datetime.utcnow().isoformat(),
                    "context": context or {}
                }
            }
        
        def validation_error_handler(error: Exception, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
            """Handle validation errors."""
            return {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Input validation failed",
                    "details": str(error),
                    "timestamp": datetime.utcnow().isoformat(),
                    "context": context or {}
                }
            }
        
        # Register handlers
        self.error_handler.register_handler(Exception, database_error_handler)
        self.error_handler.register_handler(ConnectionError, network_error_handler)
        self.error_handler.register_handler(ValueError, validation_error_handler)
    
    def create_circuit_breaker(self, name: str, config: CircuitBreakerConfig) -> CircuitBreaker:
        """Create a circuit breaker."""
        circuit_breaker = CircuitBreaker(config)
        self.circuit_breakers[name] = circuit_breaker
        self.logger.info(f"Created circuit breaker: {name}")
        return circuit_breaker
    
    def create_retry_handler(self, name: str, config: RetryConfig) -> RetryHandler:
        """Create a retry handler."""
        retry_handler = RetryHandler(config)
        self.retry_handlers[name] = retry_handler
        self.logger.info(f"Created retry handler: {name}")
        return retry_handler
    
    def create_rate_limiter(self, name: str, config: RateLimitConfig) -> RateLimiter:
        """Create a rate limiter."""
        rate_limiter = RateLimiter(config)
        self.rate_limiters[name] = rate_limiter
        self.logger.info(f"Created rate limiter: {name}")
        return rate_limiter
    
    def create_timeout_handler(self, name: str, timeout: float) -> TimeoutHandler:
        """Create a timeout handler."""
        timeout_handler = TimeoutHandler(timeout)
        self.timeout_handlers[name] = timeout_handler
        self.logger.info(f"Created timeout handler: {name}")
        return timeout_handler
    
    def create_bulkhead(self, name: str, max_concurrent: int) -> Bulkhead:
        """Create a bulkhead."""
        bulkhead = Bulkhead(max_concurrent, name)
        self.bulkheads[name] = bulkhead
        self.logger.info(f"Created bulkhead: {name}")
        return bulkhead
    
    async def execute_with_resilience(
        self,
        func: Callable,
        circuit_breaker_name: Optional[str] = None,
        retry_handler_name: Optional[str] = None,
        rate_limiter_name: Optional[str] = None,
        timeout_handler_name: Optional[str] = None,
        bulkhead_name: Optional[str] = None,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with all resilience patterns applied."""
        try:
            # Apply rate limiting
            if rate_limiter_name and rate_limiter_name in self.rate_limiters:
                rate_limiter = self.rate_limiters[rate_limiter_name]
                if not await rate_limiter.acquire():
                    raise Exception("Rate limit exceeded")
            
            # Apply bulkhead
            if bulkhead_name and bulkhead_name in self.bulkheads:
                bulkhead = self.bulkheads[bulkhead_name]
                async with bulkhead.acquire():
                    return await self._execute_with_patterns(
                        func, circuit_breaker_name, retry_handler_name, timeout_handler_name, *args, **kwargs
                    )
            else:
                return await self._execute_with_patterns(
                    func, circuit_breaker_name, retry_handler_name, timeout_handler_name, *args, **kwargs
                )
        
        except Exception as e:
            return self.error_handler.handle_error(e, {
                "function": func.__name__,
                "circuit_breaker": circuit_breaker_name,
                "retry_handler": retry_handler_name,
                "rate_limiter": rate_limiter_name,
                "timeout_handler": timeout_handler_name,
                "bulkhead": bulkhead_name
            })
    
    async def _execute_with_patterns(
        self,
        func: Callable,
        circuit_breaker_name: Optional[str],
        retry_handler_name: Optional[str],
        timeout_handler_name: Optional[str],
        *args,
        **kwargs
    ) -> Any:
        """Execute function with circuit breaker, retry, and timeout patterns."""
        # Apply timeout
        if timeout_handler_name and timeout_handler_name in self.timeout_handlers:
            timeout_handler = self.timeout_handlers[timeout_handler_name]
            func = lambda: timeout_handler.execute(func, *args, **kwargs)
        
        # Apply retry
        if retry_handler_name and retry_handler_name in self.retry_handlers:
            retry_handler = self.retry_handlers[retry_handler_name]
            func = lambda: retry_handler.execute(func, *args, **kwargs)
        
        # Apply circuit breaker
        if circuit_breaker_name and circuit_breaker_name in self.circuit_breakers:
            circuit_breaker = self.circuit_breakers[circuit_breaker_name]
            return await circuit_breaker.call(func, *args, **kwargs)
        else:
            return await func() if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
    
    def get_resilience_status(self) -> Dict[str, Any]:
        """Get overall resilience status."""
        circuit_breaker_status = {
            name: cb.get_state() for name, cb in self.circuit_breakers.items()
        }
        
        rate_limiter_status = {
            name: rl.get_stats() for name, rl in self.rate_limiters.items()
        }
        
        bulkhead_status = {
            name: bh.get_stats() for name, bh in self.bulkheads.items()
        }
        
        error_stats = self.error_handler.get_error_stats()
        
        return {
            "circuit_breakers": circuit_breaker_status,
            "rate_limiters": rate_limiter_status,
            "bulkheads": bulkhead_status,
            "error_stats": error_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of resilience components."""
        open_circuits = sum(1 for cb in self.circuit_breakers.values() if cb.state == CircuitState.OPEN)
        total_circuits = len(self.circuit_breakers)
        
        # Check rate limiters
        rate_limited = any(not rl.get_stats()["requests_in_window"] < rl.config.requests_per_minute 
                          for rl in self.rate_limiters.values())
        
        # Check bulkheads
        overloaded_bulkheads = any(bh.active_operations >= bh.max_concurrent 
                                 for bh in self.bulkheads.values())
        
        # Determine overall health
        if open_circuits > 0 or rate_limited or overloaded_bulkheads:
            status = "degraded"
        else:
            status = "healthy"
        
        return {
            "status": status,
            "open_circuits": open_circuits,
            "total_circuits": total_circuits,
            "rate_limited": rate_limited,
            "overloaded_bulkheads": overloaded_bulkheads,
            "timestamp": datetime.utcnow().isoformat()
        }
