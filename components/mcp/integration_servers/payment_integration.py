"""
Payment Processor Integration

This module contains integration logic for major payment processors including
Stripe, PayPal, Square, and other popular payment systems.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import aiohttp
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    IntegrationPlatform,
    PaymentIntegrationRequest,
    IntegrationResponse,
    IntegrationListResponse,
)

logger = structlog.get_logger(__name__)


class PaymentIntegrationService:
    """Payment processor integration service."""
    
    def __init__(self):
        """Initialize payment integration service."""
        self.logger = logger.bind(service="payment_integration")
        self.supported_processors = {
            "stripe": self._integrate_stripe,
            "paypal": self._integrate_paypal,
            "square": self._integrate_square,
            "authorize_net": self._integrate_authorize_net,
            "braintree": self._integrate_braintree,
            "adyen": self._integrate_adyen,
        }
    
    async def integrate_payment_processor(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """
        Integrate with a payment processor.
        
        Args:
            request: Payment integration request
            
        Returns:
            Integration response with processor details
        """
        try:
            self.logger.info("Integrating payment processor", processor_name=request.platform_name)
            
            # Normalize processor name
            processor_key = request.platform_name.lower().replace(" ", "_")
            
            if processor_key not in self.supported_processors:
                return IntegrationResponse(
                    success=False,
                    message=f"Unsupported payment processor: {request.platform_name}",
                    errors=[f"Supported processors: {', '.join(self.supported_processors.keys())}"]
                )
            
            # Call processor-specific integration
            integration_func = self.supported_processors[processor_key]
            result = await integration_func(request)
            
            self.logger.info("Payment processor integrated successfully", processor_name=request.platform_name)
            return result
            
        except Exception as e:
            self.logger.error("Failed to integrate payment processor", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to integrate payment processor: {str(e)}",
                errors=[str(e)]
            )
    
    async def _integrate_stripe(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with Stripe payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["secret_key", "publishable_key"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Stripe credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            secret_key = request.api_credentials["secret_key"]
            publishable_key = request.api_credentials["publishable_key"]
            
            # Determine if it's test or live mode
            is_test_mode = secret_key.startswith("sk_test_")
            
            api_url = "https://api.stripe.com/v1/account"
            
            # Test connection
            headers = {
                "Authorization": f"Bearer {secret_key}",
                "Stripe-Version": "2023-10-26"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        account_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="2023-10-26",
                            integration_config={
                                "api_version": "2023-10-26",
                                "publishable_key": publishable_key,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 100,  # Stripe rate limit
                                "test_mode": is_test_mode,
                                "account_info": account_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "account_id": account_data.get("id"),
                                "account_name": account_data.get("display_name"),
                                "country": account_data.get("country"),
                                "currency": account_data.get("default_currency"),
                                "charges_enabled": account_data.get("charges_enabled"),
                                "payouts_enabled": account_data.get("payouts_enabled"),
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Stripe integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Stripe API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Stripe integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Stripe integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_paypal(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with PayPal payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["client_id", "client_secret"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required PayPal credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            client_id = request.api_credentials["client_id"]
            client_secret = request.api_credentials["client_secret"]
            
            # Determine if it's sandbox or live mode
            is_sandbox = "sandbox" in client_id.lower() or "sb-" in client_id.lower()
            base_url = "https://api.sandbox.paypal.com" if is_sandbox else "https://api.paypal.com"
            
            # Get access token
            token_url = f"{base_url}/v1/oauth2/token"
            token_data = {
                "grant_type": "client_credentials"
            }
            
            async with aiohttp.ClientSession() as session:
                # Get access token
                async with session.post(
                    token_url,
                    data=token_data,
                    auth=aiohttp.BasicAuth(client_id, client_secret),
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as token_response:
                    if token_response.status != 200:
                        error_text = await token_response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to get PayPal access token",
                            errors=[f"HTTP {token_response.status}: {error_text}"]
                        )
                    
                    token_data = await token_response.json()
                    access_token = token_data.get("access_token")
                    
                    # Test API with access token
                    api_url = f"{base_url}/v1/identity/oauth2/userinfo"
                    headers = {
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    }
                    
                    async with session.get(
                        api_url,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=30)
                    ) as response:
                        if response.status == 200:
                            user_data = await response.json()
                            
                            # Create integration platform
                            platform = IntegrationPlatform(
                                platform_name=request.platform_name,
                                platform_type=request.platform_type,
                                platform_version="v1",
                                integration_config={
                                    "api_version": "v1",
                                    "base_url": base_url,
                                    "webhook_events": request.webhook_events,
                                    "rate_limit": 500,  # PayPal rate limit
                                    "sandbox_mode": is_sandbox,
                                    "user_info": user_data,
                                },
                                credentials=request.api_credentials,
                                sync_frequency_minutes=request.sync_frequency_minutes,
                                platform_data={
                                    "user_id": user_data.get("user_id"),
                                    "email": user_data.get("email"),
                                    "verified": user_data.get("verified"),
                                    "account_type": user_data.get("account_type"),
                                }
                            )
                            
                            return IntegrationResponse(
                                success=True,
                                message="PayPal integration successful",
                                data=platform.model_dump()
                            )
                        else:
                            error_text = await response.text()
                            return IntegrationResponse(
                                success=False,
                                message="Failed to connect to PayPal API",
                                errors=[f"HTTP {response.status}: {error_text}"]
                            )
                        
        except Exception as e:
            self.logger.error("PayPal integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="PayPal integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_square(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with Square payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["application_id", "access_token", "location_id"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Square credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            application_id = request.api_credentials["application_id"]
            access_token = request.api_credentials["access_token"]
            location_id = request.api_credentials["location_id"]
            
            # Determine if it's sandbox or production
            is_sandbox = "sandbox" in access_token.lower()
            base_url = "https://connect.squareupsandbox.com" if is_sandbox else "https://connect.squareup.com"
            
            api_url = f"{base_url}/v2/locations/{location_id}"
            
            # Test connection
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Square-Version": "2023-10-18",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        location_data = await response.json()
                        location_info = location_data.get("location", {})
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="2023-10-18",
                            integration_config={
                                "api_version": "2023-10-18",
                                "base_url": base_url,
                                "application_id": application_id,
                                "location_id": location_id,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # Square rate limit
                                "sandbox_mode": is_sandbox,
                                "location_info": location_info,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "location_name": location_info.get("name"),
                                "business_name": location_info.get("business_name"),
                                "currency": location_info.get("currency"),
                                "timezone": location_info.get("timezone"),
                                "country": location_info.get("country"),
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Square integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Square API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Square integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Square integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_authorize_net(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with Authorize.Net payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["api_login_id", "transaction_key", "merchant_id"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Authorize.Net credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_login_id = request.api_credentials["api_login_id"]
            transaction_key = request.api_credentials["transaction_key"]
            merchant_id = request.api_credentials["merchant_id"]
            
            # Determine if it's test or live mode
            is_test_mode = "test" in api_login_id.lower() or "sandbox" in api_login_id.lower()
            base_url = "https://apitest.authorize.net" if is_test_mode else "https://api.authorize.net"
            
            api_url = f"{base_url}/xml/v1/request.api"
            
            # Test connection with authenticateTestRequest
            test_data = {
                "authenticateTestRequest": {
                    "merchantAuthentication": {
                        "name": api_login_id,
                        "transactionKey": transaction_key
                    }
                }
            }
            
            headers = {
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    api_url,
                    json=test_data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        response_data = await response.json()
                        
                        # Check if authentication was successful
                        if response_data.get("messages", {}).get("resultCode") == "Ok":
                            # Create integration platform
                            platform = IntegrationPlatform(
                                platform_name=request.platform_name,
                                platform_type=request.platform_type,
                                platform_version="v1",
                                integration_config={
                                    "api_version": "v1",
                                    "base_url": base_url,
                                    "merchant_id": merchant_id,
                                    "webhook_events": request.webhook_events,
                                    "rate_limit": 100,  # Authorize.Net rate limit
                                    "test_mode": is_test_mode,
                                },
                                credentials=request.api_credentials,
                                sync_frequency_minutes=request.sync_frequency_minutes,
                                platform_data={
                                    "merchant_id": merchant_id,
                                    "api_login_id": api_login_id,
                                    "test_mode": is_test_mode,
                                }
                            )
                            
                            return IntegrationResponse(
                                success=True,
                                message="Authorize.Net integration successful",
                                data=platform.model_dump()
                            )
                        else:
                            error_message = response_data.get("messages", {}).get("message", [{}])[0].get("text", "Unknown error")
                            return IntegrationResponse(
                                success=False,
                                message="Authorize.Net authentication failed",
                                errors=[error_message]
                            )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Authorize.Net API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Authorize.Net integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Authorize.Net integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_braintree(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with Braintree payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["merchant_id", "public_key", "private_key"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Braintree credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            merchant_id = request.api_credentials["merchant_id"]
            public_key = request.api_credentials["public_key"]
            private_key = request.api_credentials["private_key"]
            
            # Determine if it's sandbox or production
            is_sandbox = "sandbox" in merchant_id.lower() or "test" in merchant_id.lower()
            base_url = "https://api.sandbox.braintreegateway.com" if is_sandbox else "https://api.braintreegateway.com"
            
            api_url = f"{base_url}/merchants/{merchant_id}/merchant_accounts"
            
            # Test connection
            headers = {
                "Authorization": f"Basic {public_key}:{private_key}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        merchant_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v1",
                            integration_config={
                                "api_version": "v1",
                                "base_url": base_url,
                                "merchant_id": merchant_id,
                                "public_key": public_key,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # Braintree rate limit
                                "sandbox_mode": is_sandbox,
                                "merchant_accounts": merchant_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "merchant_id": merchant_id,
                                "merchant_accounts": len(merchant_data.get("merchant_accounts", [])),
                                "sandbox_mode": is_sandbox,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Braintree integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Braintree API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Braintree integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Braintree integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_adyen(self, request: PaymentIntegrationRequest) -> IntegrationResponse:
        """Integrate with Adyen payment processor."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "merchant_account", "client_key"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Adyen credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_key = request.api_credentials["api_key"]
            merchant_account = request.api_credentials["merchant_account"]
            client_key = request.api_credentials["client_key"]
            
            # Determine if it's test or live mode
            is_test_mode = "test" in api_key.lower() or "test" in merchant_account.lower()
            base_url = "https://checkout-test.adyen.com" if is_test_mode else "https://checkout.adyen.com"
            
            api_url = f"{base_url}/v1/merchantAccounts/{merchant_account}"
            
            # Test connection
            headers = {
                "X-API-Key": api_key,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        merchant_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v1",
                            integration_config={
                                "api_version": "v1",
                                "base_url": base_url,
                                "merchant_account": merchant_account,
                                "client_key": client_key,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # Adyen rate limit
                                "test_mode": is_test_mode,
                                "merchant_info": merchant_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "merchant_account": merchant_account,
                                "client_key": client_key,
                                "test_mode": is_test_mode,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Adyen integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Adyen API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Adyen integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Adyen integration failed",
                errors=[str(e)]
            )
    
    async def get_supported_processors(self) -> List[Dict[str, Any]]:
        """Get list of supported payment processors."""
        processors = []
        for processor_key, integration_func in self.supported_processors.items():
            processors.append({
                "processor_key": processor_key,
                "processor_name": processor_key.replace("_", " ").title(),
                "supported": True,
                "integration_function": integration_func.__name__,
            })
        
        return processors
    
    async def validate_processor_credentials(self, processor_name: str, credentials: Dict[str, str]) -> IntegrationResponse:
        """
        Validate processor credentials without creating integration.
        
        Args:
            processor_name: Name of the processor
            credentials: Processor credentials
            
        Returns:
            Validation response
        """
        try:
            # Create a temporary request for validation
            request = PaymentIntegrationRequest(
                platform_name=processor_name,
                api_credentials=credentials,
                integration_config={},
                webhook_events=[],
                sync_frequency_minutes=30,
            )
            
            # Test integration without saving
            result = await self.integrate_payment_processor(request)
            
            if result.success:
                return IntegrationResponse(
                    success=True,
                    message="Credentials validated successfully",
                    data={"validated": True, "processor": processor_name}
                )
            else:
                return IntegrationResponse(
                    success=False,
                    message="Credential validation failed",
                    errors=result.errors
                )
                
        except Exception as e:
            self.logger.error("Credential validation failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Credential validation failed",
                errors=[str(e)]
            )
