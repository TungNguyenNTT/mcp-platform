"""
Test Customer Intelligence Resilience Components
Comprehensive tests for resilience, error handling, and fault tolerance.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from components.mcp.customer_intelligence.resilience import (
    ResilienceManager,
    ErrorHandler,
    RetryConfig,
    CircuitBreakerConfig,
    CustomerIntelligenceError,
    ValidationError,
    CustomerNotFoundError,
    DatabaseError,
    CacheError,
    PrivacyViolationError,
    RateLimitError,
    NetworkError,
    RateLimiter,
    GracefulDegradation,
    ErrorSeverity,
    ErrorCategory,
)


@pytest.fixture
def retry_config():
    """Retry configuration for testing."""
    return RetryConfig(max_attempts=3, base_delay=0.1, max_delay=1.0)


@pytest.fixture
def circuit_breaker_config():
    """Circuit breaker configuration for testing."""
    return CircuitBreakerConfig(failure_threshold=3, recovery_timeout=5)


@pytest.fixture
def resilience_manager(retry_config, circuit_breaker_config):
    """Resilience manager for testing."""
    return ResilienceManager(
        rate_limit_config={"max_requests": 10, "window_seconds": 60},
        retry_config=retry_config,
        circuit_breaker_config=circuit_breaker_config,
    )


@pytest.fixture
def error_handler():
    """Error handler for testing."""
    return ErrorHandler()


@pytest.fixture
def rate_limiter():
    """Rate limiter for testing."""
    return RateLimiter(max_requests=5, window_seconds=60)


@pytest.fixture
def graceful_degradation():
    """Graceful degradation handler for testing."""
    return GracefulDegradation()


class TestErrorHandling:
    """Test error handling functionality."""
    
    def test_customer_intelligence_error_creation(self):
        """Test CustomerIntelligenceError creation."""
        error = CustomerIntelligenceError(
            message="Test error",
            error_code="TEST_ERROR",
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.BUSINESS_LOGIC,
            details={"test": "value"},
            correlation_id="test-123",
            retryable=True
        )
        
        assert error.message == "Test error"
        assert error.error_code == "TEST_ERROR"
        assert error.severity == ErrorSeverity.MEDIUM
        assert error.category == ErrorCategory.BUSINESS_LOGIC
        assert error.details == {"test": "value"}
        assert error.correlation_id == "test-123"
        assert error.retryable is True
    
    def test_validation_error(self):
        """Test ValidationError creation."""
        error = ValidationError(
            message="Invalid field",
            field="email",
            value="invalid-email",
            correlation_id="test-123"
        )
        
        assert error.error_code == "VALIDATION_ERROR"
        assert error.severity == ErrorSeverity.LOW
        assert error.category == ErrorCategory.VALIDATION
        assert error.retryable is False
        assert error.details["field"] == "email"
    
    def test_customer_not_found_error(self):
        """Test CustomerNotFoundError creation."""
        customer_id = str(uuid4())
        error = CustomerNotFoundError(customer_id, "test-123")
        
        assert error.error_code == "CUSTOMER_NOT_FOUND"
        assert error.severity == ErrorSeverity.MEDIUM
        assert error.category == ErrorCategory.BUSINESS_LOGIC
        assert error.retryable is False
        assert error.details["customer_id"] == customer_id
    
    def test_database_error(self):
        """Test DatabaseError creation."""
        original_error = Exception("Connection failed")
        error = DatabaseError("SELECT", original_error, "test-123")
        
        assert error.error_code == "DATABASE_ERROR"
        assert error.severity == ErrorSeverity.HIGH
        assert error.category == ErrorCategory.DATABASE
        assert error.retryable is True
        assert error.details["operation"] == "SELECT"
    
    def test_privacy_violation_error(self):
        """Test PrivacyViolationError creation."""
        error = PrivacyViolationError("data_access", "test-123")
        
        assert error.error_code == "PRIVACY_VIOLATION"
        assert error.severity == ErrorSeverity.CRITICAL
        assert error.category == ErrorCategory.PRIVACY
        assert error.retryable is False
    
    def test_error_to_dict(self):
        """Test error to dictionary conversion."""
        error = CustomerIntelligenceError(
            message="Test error",
            error_code="TEST_ERROR",
            correlation_id="test-123"
        )
        
        error_dict = error.to_dict()
        
        assert error_dict["error_type"] == "CustomerIntelligenceError"
        assert error_dict["message"] == "Test error"
        assert error_dict["error_code"] == "TEST_ERROR"
        assert error_dict["correlation_id"] == "test-123"
        assert "timestamp" in error_dict


class TestErrorHandler:
    """Test error handler functionality."""
    
    def test_error_handler_initialization(self, error_handler):
        """Test error handler initialization."""
        assert error_handler.error_counts == {}
        assert error_handler.last_reset > 0
    
    def test_handle_customer_intelligence_error(self, error_handler):
        """Test handling CustomerIntelligenceError."""
        error = CustomerIntelligenceError(
            message="Test error",
            error_code="TEST_ERROR",
            correlation_id="test-123"
        )
        
        result = error_handler.handle_error(error, {"context": "test"})
        
        assert result["error_type"] == "CustomerIntelligenceError"
        assert result["error_code"] == "TEST_ERROR"
        assert result["correlation_id"] == "test-123"
        assert result["context"] == {"context": "test"}
        assert error_handler.error_counts["TEST_ERROR"] == 1
    
    def test_handle_generic_error(self, error_handler):
        """Test handling generic error."""
        error = Exception("Generic error")
        
        result = error_handler.handle_error(error, {"context": "test"})
        
        assert result["error_type"] == "Exception"
        assert result["error_code"] == "UNKNOWN_ERROR"
        assert result["message"] == "Generic error"
        assert error_handler.error_counts["UNKNOWN_ERROR"] == 1
    
    def test_get_error_stats(self, error_handler):
        """Test getting error statistics."""
        # Add some errors
        error_handler.handle_error(CustomerIntelligenceError("Error 1", "ERROR_1"))
        error_handler.handle_error(CustomerIntelligenceError("Error 2", "ERROR_2"))
        error_handler.handle_error(CustomerIntelligenceError("Error 1", "ERROR_1"))
        
        stats = error_handler.get_error_stats()
        
        assert stats["total_errors"] == 3
        assert stats["error_counts"]["ERROR_1"] == 2
        assert stats["error_counts"]["ERROR_2"] == 1
        assert stats["error_types"] == 2


class TestRateLimiter:
    """Test rate limiter functionality."""
    
    def test_rate_limiter_initialization(self, rate_limiter):
        """Test rate limiter initialization."""
        assert rate_limiter.max_requests == 5
        assert rate_limiter.window_seconds == 60
        assert rate_limiter.requests == {}
    
    @pytest.mark.asyncio
    async def test_rate_limiter_acquire_success(self, rate_limiter):
        """Test successful rate limiter acquire."""
        # Should not raise exception
        await rate_limiter.acquire("test-key")
        assert "test-key" in rate_limiter.requests
        assert len(rate_limiter.requests["test-key"]) == 1
    
    @pytest.mark.asyncio
    async def test_rate_limiter_acquire_limit_exceeded(self, rate_limiter):
        """Test rate limiter when limit is exceeded."""
        # Fill up the rate limit
        for _ in range(5):
            await rate_limiter.acquire("test-key")
        
        # Next request should raise RateLimitError
        with pytest.raises(RateLimitError):
            await rate_limiter.acquire("test-key")
    
    @pytest.mark.asyncio
    async def test_rate_limiter_different_keys(self, rate_limiter):
        """Test rate limiter with different keys."""
        # Fill up one key
        for _ in range(5):
            await rate_limiter.acquire("key1")
        
        # Other key should still work
        await rate_limiter.acquire("key2")
        assert len(rate_limiter.requests["key2"]) == 1


class TestGracefulDegradation:
    """Test graceful degradation functionality."""
    
    @pytest.mark.asyncio
    async def test_graceful_degradation_success(self, graceful_degradation):
        """Test graceful degradation when primary function succeeds."""
        async def primary_func():
            return "primary result"
        
        async def fallback_func():
            return "fallback result"
        
        result = await graceful_degradation.with_fallback(
            primary_func, fallback_func, "test_service", "test-123"
        )
        
        assert result == "primary result"
    
    @pytest.mark.asyncio
    async def test_graceful_degradation_fallback(self, graceful_degradation):
        """Test graceful degradation when primary function fails."""
        async def primary_func():
            raise Exception("Primary failed")
        
        async def fallback_func():
            return "fallback result"
        
        result = await graceful_degradation.with_fallback(
            primary_func, fallback_func, "test_service", "test-123"
        )
        
        assert result == "fallback result"
    
    @pytest.mark.asyncio
    async def test_graceful_degradation_both_fail(self, graceful_degradation):
        """Test graceful degradation when both functions fail."""
        async def primary_func():
            raise Exception("Primary failed")
        
        async def fallback_func():
            raise Exception("Fallback failed")
        
        with pytest.raises(Exception, match="Fallback failed"):
            await graceful_degradation.with_fallback(
                primary_func, fallback_func, "test_service", "test-123"
            )


class TestResilienceManager:
    """Test resilience manager functionality."""
    
    def test_resilience_manager_initialization(self, resilience_manager):
        """Test resilience manager initialization."""
        assert resilience_manager.rate_limiter is not None
        assert resilience_manager.retry_decorator is not None
        assert resilience_manager.database_circuit_breaker is not None
        assert resilience_manager.graceful_degradation is not None
        assert resilience_manager.error_handler is not None
    
    @pytest.mark.asyncio
    async def test_execute_with_resilience_success(self, resilience_manager):
        """Test successful execution with resilience."""
        async def test_func():
            return "success"
        
        result = await resilience_manager.execute_with_resilience(
            test_func, "test_service", "test-123"
        )
        
        assert result == "success"
    
    @pytest.mark.asyncio
    async def test_execute_with_resilience_with_fallback(self, resilience_manager):
        """Test execution with resilience and fallback."""
        async def primary_func():
            raise Exception("Primary failed")
        
        async def fallback_func():
            return "fallback success"
        
        result = await resilience_manager.execute_with_resilience(
            primary_func, "test_service", "test-123", fallback_func=fallback_func
        )
        
        assert result == "fallback success"
    
    @pytest.mark.asyncio
    async def test_execute_with_resilience_rate_limiting(self, resilience_manager):
        """Test execution with rate limiting."""
        # Fill up the rate limit
        for _ in range(10):
            await resilience_manager.rate_limiter.acquire("test-123")
        
        async def test_func():
            return "success"
        
        with pytest.raises(RateLimitError):
            await resilience_manager.execute_with_resilience(
                test_func, "test_service", "test-123"
            )
    
    def test_get_health_status(self, resilience_manager):
        """Test getting health status."""
        status = resilience_manager.get_health_status()
        
        assert "rate_limiter" in status
        assert "circuit_breaker" in status
        assert "error_handler" in status
        
        assert status["rate_limiter"]["status"] == "healthy"
        assert status["circuit_breaker"]["status"] == "healthy"
        assert "error_counts" in status["error_handler"]


class TestRetryConfig:
    """Test retry configuration."""
    
    def test_retry_config_initialization(self, retry_config):
        """Test retry configuration initialization."""
        assert retry_config.max_attempts == 3
        assert retry_config.base_delay == 0.1
        assert retry_config.max_delay == 1.0
        assert retry_config.exponential_base == 2.0


class TestCircuitBreakerConfig:
    """Test circuit breaker configuration."""
    
    def test_circuit_breaker_config_initialization(self, circuit_breaker_config):
        """Test circuit breaker configuration initialization."""
        assert circuit_breaker_config.failure_threshold == 3
        assert circuit_breaker_config.recovery_timeout == 5
        assert circuit_breaker_config.expected_exception == Exception


class TestErrorSeverity:
    """Test error severity enum."""
    
    def test_error_severity_values(self):
        """Test error severity enum values."""
        assert ErrorSeverity.LOW.value == "low"
        assert ErrorSeverity.MEDIUM.value == "medium"
        assert ErrorSeverity.HIGH.value == "high"
        assert ErrorSeverity.CRITICAL.value == "critical"


class TestErrorCategory:
    """Test error category enum."""
    
    def test_error_category_values(self):
        """Test error category enum values."""
        assert ErrorCategory.VALIDATION.value == "validation"
        assert ErrorCategory.AUTHENTICATION.value == "authentication"
        assert ErrorCategory.AUTHORIZATION.value == "authorization"
        assert ErrorCategory.DATABASE.value == "database"
        assert ErrorCategory.CACHE.value == "cache"
        assert ErrorCategory.NETWORK.value == "network"
        assert ErrorCategory.BUSINESS_LOGIC.value == "business_logic"
        assert ErrorCategory.SYSTEM.value == "system"
        assert ErrorCategory.PRIVACY.value == "privacy"
