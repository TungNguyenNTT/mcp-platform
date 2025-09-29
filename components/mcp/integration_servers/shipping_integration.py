"""
Shipping Provider Integration

This module contains integration logic for major shipping providers including
FedEx, UPS, DHL, USPS, and other popular shipping services.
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
    ShippingIntegrationRequest,
    IntegrationResponse,
    IntegrationListResponse,
)

logger = structlog.get_logger(__name__)


class ShippingIntegrationService:
    """Shipping provider integration service."""
    
    def __init__(self):
        """Initialize shipping integration service."""
        self.logger = logger.bind(service="shipping_integration")
        self.supported_providers = {
            "fedex": self._integrate_fedex,
            "ups": self._integrate_ups,
            "dhl": self._integrate_dhl,
            "usps": self._integrate_usps,
            "canada_post": self._integrate_canada_post,
            "royal_mail": self._integrate_royal_mail,
        }
    
    async def integrate_shipping_provider(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """
        Integrate with a shipping provider.
        
        Args:
            request: Shipping integration request
            
        Returns:
            Integration response with provider details
        """
        try:
            self.logger.info("Integrating shipping provider", provider_name=request.platform_name)
            
            # Normalize provider name
            provider_key = request.platform_name.lower().replace(" ", "_")
            
            if provider_key not in self.supported_providers:
                return IntegrationResponse(
                    success=False,
                    message=f"Unsupported shipping provider: {request.platform_name}",
                    errors=[f"Supported providers: {', '.join(self.supported_providers.keys())}"]
                )
            
            # Call provider-specific integration
            integration_func = self.supported_providers[provider_key]
            result = await integration_func(request)
            
            self.logger.info("Shipping provider integrated successfully", provider_name=request.platform_name)
            return result
            
        except Exception as e:
            self.logger.error("Failed to integrate shipping provider", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to integrate shipping provider: {str(e)}",
                errors=[str(e)]
            )
    
    async def _integrate_fedex(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with FedEx shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "api_secret", "account_number"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required FedEx credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_key = request.api_credentials["api_key"]
            api_secret = request.api_credentials["api_secret"]
            account_number = request.api_credentials["account_number"]
            
            # Determine if it's test or production
            is_test_mode = "test" in api_key.lower() or "sandbox" in api_key.lower()
            base_url = "https://apis-sandbox.fedex.com" if is_test_mode else "https://apis.fedex.com"
            
            # Get OAuth token
            token_url = f"{base_url}/oauth/token"
            token_data = {
                "grant_type": "client_credentials",
                "client_id": api_key,
                "client_secret": api_secret
            }
            
            async with aiohttp.ClientSession() as session:
                # Get access token
                async with session.post(
                    token_url,
                    data=token_data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as token_response:
                    if token_response.status != 200:
                        error_text = await token_response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to get FedEx access token",
                            errors=[f"HTTP {token_response.status}: {error_text}"]
                        )
                    
                    token_data = await token_response.json()
                    access_token = token_data.get("access_token")
                    
                    # Test API with access token
                    api_url = f"{base_url}/track/v1/trackingnumbers"
                    headers = {
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    }
                    
                    # Test with a dummy tracking number
                    test_data = {
                        "trackingInfo": [
                            {
                                "trackingNumberInfo": {
                                    "trackingNumber": "1234567890"
                                }
                            }
                        ]
                    }
                    
                    async with session.post(
                        api_url,
                        json=test_data,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=30)
                    ) as response:
                        # FedEx returns 400 for invalid tracking numbers, but that means auth worked
                        if response.status in [200, 400]:
                            # Create integration platform
                            platform = IntegrationPlatform(
                                platform_name=request.platform_name,
                                platform_type=request.platform_type,
                                platform_version="v1",
                                integration_config={
                                    "api_version": "v1",
                                    "base_url": base_url,
                                    "account_number": account_number,
                                    "webhook_events": request.webhook_events,
                                    "rate_limit": 1000,  # FedEx rate limit
                                    "test_mode": is_test_mode,
                                },
                                credentials=request.api_credentials,
                                sync_frequency_minutes=request.sync_frequency_minutes,
                                platform_data={
                                    "account_number": account_number,
                                    "test_mode": is_test_mode,
                                }
                            )
                            
                            return IntegrationResponse(
                                success=True,
                                message="FedEx integration successful",
                                data=platform.model_dump()
                            )
                        else:
                            error_text = await response.text()
                            return IntegrationResponse(
                                success=False,
                                message="Failed to connect to FedEx API",
                                errors=[f"HTTP {response.status}: {error_text}"]
                            )
                        
        except Exception as e:
            self.logger.error("FedEx integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="FedEx integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_ups(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with UPS shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["access_key", "username", "password", "account_number"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required UPS credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            access_key = request.api_credentials["access_key"]
            username = request.api_credentials["username"]
            password = request.api_credentials["password"]
            account_number = request.api_credentials["account_number"]
            
            # Determine if it's test or production
            is_test_mode = "test" in access_key.lower() or "sandbox" in access_key.lower()
            base_url = "https://onlinetools.ups.com" if not is_test_mode else "https://onlinetools.ups.com"
            
            api_url = f"{base_url}/api/track/v1/details/{account_number}"
            
            # Test connection
            headers = {
                "AccessLicenseNumber": access_key,
                "Username": username,
                "Password": password,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    # UPS returns 404 for invalid tracking numbers, but that means auth worked
                    if response.status in [200, 404]:
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v1",
                            integration_config={
                                "api_version": "v1",
                                "base_url": base_url,
                                "account_number": account_number,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # UPS rate limit
                                "test_mode": is_test_mode,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "account_number": account_number,
                                "test_mode": is_test_mode,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="UPS integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to UPS API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("UPS integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="UPS integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_dhl(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with DHL shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "api_secret"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required DHL credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_key = request.api_credentials["api_key"]
            api_secret = request.api_credentials["api_secret"]
            
            # Determine if it's test or production
            is_test_mode = "test" in api_key.lower() or "sandbox" in api_key.lower()
            base_url = "https://api-eu.dhl.com" if not is_test_mode else "https://api-eu.dhl.com"
            
            api_url = f"{base_url}/track/shipments"
            
            # Test connection
            headers = {
                "DHL-API-Key": api_key,
                "Content-Type": "application/json"
            }
            
            # Test with a dummy tracking number
            params = {
                "trackingNumber": "1234567890"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    # DHL returns 404 for invalid tracking numbers, but that means auth worked
                    if response.status in [200, 404]:
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v1",
                            integration_config={
                                "api_version": "v1",
                                "base_url": base_url,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # DHL rate limit
                                "test_mode": is_test_mode,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "test_mode": is_test_mode,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="DHL integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to DHL API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("DHL integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="DHL integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_usps(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with USPS shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["user_id", "password"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required USPS credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            user_id = request.api_credentials["user_id"]
            password = request.api_credentials["password"]
            
            # USPS API URL
            base_url = "https://secure.shippingapis.com"
            api_url = f"{base_url}/ShippingAPI.dll"
            
            # Test connection with tracking API
            params = {
                "API": "TrackV2",
                "XML": f"<TrackRequest USERID='{user_id}'><TrackID ID='1234567890'></TrackID></TrackRequest>"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    # USPS returns error for invalid tracking numbers, but that means auth worked
                    if response.status == 200:
                        response_text = await response.text()
                        # Check if it's an authentication error or just invalid tracking
                        if "USERID" in response_text and "Invalid" not in response_text:
                            # Create integration platform
                            platform = IntegrationPlatform(
                                platform_name=request.platform_name,
                                platform_type=request.platform_type,
                                platform_version="v2",
                                integration_config={
                                    "api_version": "v2",
                                    "base_url": base_url,
                                    "user_id": user_id,
                                    "webhook_events": request.webhook_events,
                                    "rate_limit": 1000,  # USPS rate limit
                                    "test_mode": False,  # USPS doesn't have test mode
                                },
                                credentials=request.api_credentials,
                                sync_frequency_minutes=request.sync_frequency_minutes,
                                platform_data={
                                    "user_id": user_id,
                                    "test_mode": False,
                                }
                            )
                            
                            return IntegrationResponse(
                                success=True,
                                message="USPS integration successful",
                                data=platform.model_dump()
                            )
                        else:
                            return IntegrationResponse(
                                success=False,
                                message="USPS authentication failed",
                                errors=["Invalid USERID or credentials"]
                            )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to USPS API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("USPS integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="USPS integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_canada_post(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with Canada Post shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "customer_number"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Canada Post credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_key = request.api_credentials["api_key"]
            customer_number = request.api_credentials["customer_number"]
            
            # Determine if it's test or production
            is_test_mode = "test" in api_key.lower() or "sandbox" in api_key.lower()
            base_url = "https://soa-gw.canadapost.ca" if not is_test_mode else "https://ct.soa-gw.canadapost.ca"
            
            api_url = f"{base_url}/rs/track/pin/1234567890123456/summary"
            
            # Test connection
            headers = {
                "Authorization": f"Basic {api_key}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    # Canada Post returns 404 for invalid tracking numbers, but that means auth worked
                    if response.status in [200, 404]:
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v1",
                            integration_config={
                                "api_version": "v1",
                                "base_url": base_url,
                                "customer_number": customer_number,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 1000,  # Canada Post rate limit
                                "test_mode": is_test_mode,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "customer_number": customer_number,
                                "test_mode": is_test_mode,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Canada Post integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Canada Post API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Canada Post integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Canada Post integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_royal_mail(self, request: ShippingIntegrationRequest) -> IntegrationResponse:
        """Integrate with Royal Mail shipping provider."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "client_id", "client_secret"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Royal Mail credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            api_key = request.api_credentials["api_key"]
            client_id = request.api_credentials["client_id"]
            client_secret = request.api_credentials["client_secret"]
            
            # Determine if it's test or production
            is_test_mode = "test" in api_key.lower() or "sandbox" in api_key.lower()
            base_url = "https://api.royalmail.net" if not is_test_mode else "https://api.royalmail.net"
            
            # Get OAuth token
            token_url = f"{base_url}/oauth/token"
            token_data = {
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret
            }
            
            async with aiohttp.ClientSession() as session:
                # Get access token
                async with session.post(
                    token_url,
                    data=token_data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as token_response:
                    if token_response.status != 200:
                        error_text = await token_response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to get Royal Mail access token",
                            errors=[f"HTTP {token_response.status}: {error_text}"]
                        )
                    
                    token_data = await token_response.json()
                    access_token = token_data.get("access_token")
                    
                    # Test API with access token
                    api_url = f"{base_url}/shipping/v1/shipments"
                    headers = {
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    }
                    
                    async with session.get(
                        api_url,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=30)
                    ) as response:
                        # Royal Mail returns 200 or 400 for valid auth
                        if response.status in [200, 400]:
                            # Create integration platform
                            platform = IntegrationPlatform(
                                platform_name=request.platform_name,
                                platform_type=request.platform_type,
                                platform_version="v1",
                                integration_config={
                                    "api_version": "v1",
                                    "base_url": base_url,
                                    "client_id": client_id,
                                    "webhook_events": request.webhook_events,
                                    "rate_limit": 1000,  # Royal Mail rate limit
                                    "test_mode": is_test_mode,
                                },
                                credentials=request.api_credentials,
                                sync_frequency_minutes=request.sync_frequency_minutes,
                                platform_data={
                                    "client_id": client_id,
                                    "test_mode": is_test_mode,
                                }
                            )
                            
                            return IntegrationResponse(
                                success=True,
                                message="Royal Mail integration successful",
                                data=platform.model_dump()
                            )
                        else:
                            error_text = await response.text()
                            return IntegrationResponse(
                                success=False,
                                message="Failed to connect to Royal Mail API",
                                errors=[f"HTTP {response.status}: {error_text}"]
                            )
                        
        except Exception as e:
            self.logger.error("Royal Mail integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Royal Mail integration failed",
                errors=[str(e)]
            )
    
    async def get_supported_providers(self) -> List[Dict[str, Any]]:
        """Get list of supported shipping providers."""
        providers = []
        for provider_key, integration_func in self.supported_providers.items():
            providers.append({
                "provider_key": provider_key,
                "provider_name": provider_key.replace("_", " ").title(),
                "supported": True,
                "integration_function": integration_func.__name__,
            })
        
        return providers
    
    async def validate_provider_credentials(self, provider_name: str, credentials: Dict[str, str]) -> IntegrationResponse:
        """
        Validate provider credentials without creating integration.
        
        Args:
            provider_name: Name of the provider
            credentials: Provider credentials
            
        Returns:
            Validation response
        """
        try:
            # Create a temporary request for validation
            request = ShippingIntegrationRequest(
                platform_name=provider_name,
                api_credentials=credentials,
                integration_config={},
                webhook_events=[],
                sync_frequency_minutes=120,
            )
            
            # Test integration without saving
            result = await self.integrate_shipping_provider(request)
            
            if result.success:
                return IntegrationResponse(
                    success=True,
                    message="Credentials validated successfully",
                    data={"validated": True, "provider": provider_name}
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
