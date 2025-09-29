"""
Workflow Orchestration Resilience Components
Handles error handling, retries, and circuit breakers for workflow orchestration.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from enum import Enum

import structlog

logger = structlog.get_logger(__name__)


class ErrorType(Enum):
    """Types of errors that can occur."""
    VALIDATION_ERROR = "validation_error"
    WORKFLOW_NOT_FOUND = "workflow_not_found"
    EXECUTION_ERROR = "execution_error"
    DEPENDENCY_ERROR = "dependency_error"
    DATABASE_ERROR = "database_error"
    CACHE_ERROR = "cache_error"
    TEMPORAL_ERROR = "temporal_error"
    KESTRA_ERROR = "kestra_error"
    TIMEOUT_ERROR = "timeout_error"
    UNKNOWN_ERROR = "unknown_error"


class WorkflowOrchestrationError(Exception):
    """Base exception for workflow orchestration errors."""
    pass


class ValidationError(WorkflowOrchestrationError):
    """Validation error."""
    pass


class WorkflowNotFoundError(WorkflowOrchestrationError):
    """Workflow not found error."""
    pass


class WorkflowExecutionError(WorkflowOrchestrationError):
    """Workflow execution error."""
    pass


class DependencyResolutionError(WorkflowOrchestrationError):
    """Dependency resolution error."""
    pass


class DatabaseError(WorkflowOrchestrationError):
    """Database error."""
    pass


class CacheError(WorkflowOrchestrationError):
    """Cache error."""
    pass


class RetryConfig:
    """Configuration for retry behavior."""
    
    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter


class CircuitBreakerConfig:
    """Configuration for circuit breaker behavior."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
        expected_exception: type = Exception
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception


class ResilienceManager:
    """Manager for resilience patterns."""
    
    def __init__(self):
        """Initialize the resilience manager."""
        self.logger = logger.bind(service="resilience")
        self.circuit_breakers: Dict[str, Dict[str, Any]] = {}
        
        self.logger.info("Resilience Manager initialized")
    
    def get_retry_config(self, operation_type: str) -> RetryConfig:
        """Get retry configuration for an operation type."""
        configs = {
            "workflow_execution": RetryConfig(max_attempts=3, initial_delay=1.0),
            "dependency_resolution": RetryConfig(max_attempts=5, initial_delay=2.0),
            "database_operation": RetryConfig(max_attempts=3, initial_delay=0.5),
            "external_api_call": RetryConfig(max_attempts=3, initial_delay=1.0),
            "default": RetryConfig()
        }
        
        return configs.get(operation_type, configs["default"])
    
    def get_circuit_breaker_config(self, service_name: str) -> CircuitBreakerConfig:
        """Get circuit breaker configuration for a service."""
        configs = {
            "database": CircuitBreakerConfig(failure_threshold=5, recovery_timeout=30.0),
            "cache": CircuitBreakerConfig(failure_threshold=10, recovery_timeout=60.0),
            "temporal": CircuitBreakerConfig(failure_threshold=3, recovery_timeout=120.0),
            "kestra": CircuitBreakerConfig(failure_threshold=3, recovery_timeout=120.0),
            "default": CircuitBreakerConfig()
        }
        
        return configs.get(service_name, configs["default"])
    
    def is_circuit_breaker_open(self, service_name: str) -> bool:
        """Check if circuit breaker is open for a service."""
        if service_name not in self.circuit_breakers:
            return False
        
        cb_state = self.circuit_breakers[service_name]
        if cb_state["state"] == "open":
            # Check if recovery timeout has passed
            if datetime.now(timezone.utc).timestamp() - cb_state["last_failure_time"] > cb_state["recovery_timeout"]:
                # Reset to half-open
                cb_state["state"] = "half_open"
                return False
            return True
        
        return False
    
    def record_success(self, service_name: str) -> None:
        """Record a successful operation."""
        if service_name in self.circuit_breakers:
            cb_state = self.circuit_breakers[service_name]
            if cb_state["state"] == "half_open":
                # Reset to closed
                cb_state["state"] = "closed"
                cb_state["failure_count"] = 0
    
    def record_failure(self, service_name: str) -> None:
        """Record a failed operation."""
        if service_name not in self.circuit_breakers:
            config = self.get_circuit_breaker_config(service_name)
            self.circuit_breakers[service_name] = {
                "state": "closed",
                "failure_count": 0,
                "last_failure_time": 0,
                "recovery_timeout": config.recovery_timeout
            }
        
        cb_state = self.circuit_breakers[service_name]
        cb_state["failure_count"] += 1
        cb_state["last_failure_time"] = datetime.now(timezone.utc).timestamp()
        
        config = self.get_circuit_breaker_config(service_name)
        if cb_state["failure_count"] >= config.failure_threshold:
            cb_state["state"] = "open"
            self.logger.warning("Circuit breaker opened", service_name=service_name)


class ErrorHandler:
    """Handler for error processing and recovery."""
    
    def __init__(self):
        """Initialize the error handler."""
        self.logger = logger.bind(service="error_handler")
        
        self.logger.info("Error Handler initialized")
    
    def classify_error(self, error: Exception) -> ErrorType:
        """Classify an error by type."""
        error_type = type(error).__name__
        
        if "ValidationError" in error_type:
            return ErrorType.VALIDATION_ERROR
        elif "WorkflowNotFoundError" in error_type:
            return ErrorType.WORKFLOW_NOT_FOUND
        elif "ExecutionError" in error_type:
            return ErrorType.EXECUTION_ERROR
        elif "DependencyError" in error_type:
            return ErrorType.DEPENDENCY_ERROR
        elif "DatabaseError" in error_type:
            return ErrorType.DATABASE_ERROR
        elif "CacheError" in error_type:
            return ErrorType.CACHE_ERROR
        elif "TemporalError" in error_type:
            return ErrorType.TEMPORAL_ERROR
        elif "KestraError" in error_type:
            return ErrorType.KESTRA_ERROR
        elif "TimeoutError" in error_type:
            return ErrorType.TIMEOUT_ERROR
        else:
            return ErrorType.UNKNOWN_ERROR
    
    def should_retry(self, error: Exception, attempt: int, max_attempts: int) -> bool:
        """Determine if an operation should be retried."""
        if attempt >= max_attempts:
            return False
        
        error_type = self.classify_error(error)
        
        # Don't retry validation errors or workflow not found errors
        if error_type in [ErrorType.VALIDATION_ERROR, ErrorType.WORKFLOW_NOT_FOUND]:
            return False
        
        # Retry other errors
        return True
    
    def get_retry_delay(self, attempt: int, config: RetryConfig) -> float:
        """Calculate retry delay with exponential backoff."""
        delay = min(
            config.initial_delay * (config.exponential_base ** attempt),
            config.max_delay
        )
        
        if config.jitter:
            # Add jitter to prevent thundering herd
            import random
            jitter_factor = random.uniform(0.5, 1.5)
            delay *= jitter_factor
        
        return delay
    
    def create_error_response(
        self,
        error: Exception,
        operation: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create a structured error response."""
        error_type = self.classify_error(error)
        
        response = {
            "success": False,
            "error": {
                "type": error_type.value,
                "message": str(error),
                "operation": operation,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        }
        
        if context:
            response["error"]["context"] = context
        
        # Add specific error details based on type
        if error_type == ErrorType.VALIDATION_ERROR:
            response["error"]["details"] = "Input validation failed"
        elif error_type == ErrorType.WORKFLOW_NOT_FOUND:
            response["error"]["details"] = "Workflow not found"
        elif error_type == ErrorType.EXECUTION_ERROR:
            response["error"]["details"] = "Workflow execution failed"
        elif error_type == ErrorType.DEPENDENCY_ERROR:
            response["error"]["details"] = "Dependency resolution failed"
        elif error_type == ErrorType.DATABASE_ERROR:
            response["error"]["details"] = "Database operation failed"
        elif error_type == ErrorType.CACHE_ERROR:
            response["error"]["details"] = "Cache operation failed"
        elif error_type == ErrorType.TIMEOUT_ERROR:
            response["error"]["details"] = "Operation timed out"
        else:
            response["error"]["details"] = "Unknown error occurred"
        
        return response
