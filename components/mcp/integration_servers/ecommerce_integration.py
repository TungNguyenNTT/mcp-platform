"""
E-commerce Platform Integration

This module contains integration logic for major e-commerce platforms including
Shopify, WooCommerce, Magento, and other popular platforms.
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
    EcommerceIntegrationRequest,
    IntegrationResponse,
    IntegrationListResponse,
)

logger = structlog.get_logger(__name__)


class EcommerceIntegrationService:
    """E-commerce platform integration service."""
    
    def __init__(self):
        """Initialize e-commerce integration service."""
        self.logger = logger.bind(service="ecommerce_integration")
        self.supported_platforms = {
            "shopify": self._integrate_shopify,
            "woocommerce": self._integrate_woocommerce,
            "magento": self._integrate_magento,
            "bigcommerce": self._integrate_bigcommerce,
            "prestashop": self._integrate_prestashop,
        }
    
    async def integrate_ecommerce_platform(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """
        Integrate with an e-commerce platform.
        
        Args:
            request: E-commerce integration request
            
        Returns:
            Integration response with platform details
        """
        try:
            self.logger.info("Integrating e-commerce platform", platform_name=request.platform_name)
            
            # Normalize platform name
            platform_key = request.platform_name.lower().replace(" ", "_")
            
            if platform_key not in self.supported_platforms:
                return IntegrationResponse(
                    success=False,
                    message=f"Unsupported e-commerce platform: {request.platform_name}",
                    errors=[f"Supported platforms: {', '.join(self.supported_platforms.keys())}"]
                )
            
            # Call platform-specific integration
            integration_func = self.supported_platforms[platform_key]
            result = await integration_func(request)
            
            self.logger.info("E-commerce platform integrated successfully", platform_name=request.platform_name)
            return result
            
        except Exception as e:
            self.logger.error("Failed to integrate e-commerce platform", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to integrate e-commerce platform: {str(e)}",
                errors=[str(e)]
            )
    
    async def _integrate_shopify(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """Integrate with Shopify platform."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "api_secret", "shop_domain"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Shopify credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            shop_domain = request.api_credentials["shop_domain"]
            api_key = request.api_credentials["api_key"]
            api_secret = request.api_credentials["api_secret"]
            
            # Create Shopify API URL
            if not shop_domain.startswith("http"):
                shop_domain = f"https://{shop_domain}"
            if not shop_domain.endswith(".myshopify.com"):
                shop_domain = f"{shop_domain}.myshopify.com"
            
            api_url = f"{shop_domain}/admin/api/2023-10/shop.json"
            
            # Test connection
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    auth=aiohttp.BasicAuth(api_key, api_secret),
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        shop_data = await response.json()
                        shop_info = shop_data.get("shop", {})
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="2023-10",
                            integration_config={
                                "api_version": "2023-10",
                                "shop_domain": shop_domain,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 40,  # Shopify rate limit
                                "shop_info": shop_info,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "shop_name": shop_info.get("name"),
                                "shop_email": shop_info.get("email"),
                                "shop_currency": shop_info.get("currency"),
                                "shop_timezone": shop_info.get("timezone"),
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Shopify integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Shopify API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Shopify integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Shopify integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_woocommerce(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """Integrate with WooCommerce platform."""
        try:
            # Validate required credentials
            required_credentials = ["consumer_key", "consumer_secret", "store_url"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required WooCommerce credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            store_url = request.api_credentials["store_url"]
            consumer_key = request.api_credentials["consumer_key"]
            consumer_secret = request.api_credentials["consumer_secret"]
            
            # Ensure proper URL format
            if not store_url.startswith("http"):
                store_url = f"https://{store_url}"
            if not store_url.endswith("/"):
                store_url = f"{store_url}/"
            
            api_url = f"{store_url}wp-json/wc/v3/system_status"
            
            # Test connection
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    auth=aiohttp.BasicAuth(consumer_key, consumer_secret),
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        system_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v3",
                            integration_config={
                                "api_version": "v3",
                                "store_url": store_url,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 100,  # WooCommerce rate limit
                                "system_info": system_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "store_name": system_data.get("settings", {}).get("title"),
                                "store_description": system_data.get("settings", {}).get("description"),
                                "currency": system_data.get("settings", {}).get("currency"),
                                "timezone": system_data.get("settings", {}).get("timezone"),
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="WooCommerce integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to WooCommerce API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("WooCommerce integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="WooCommerce integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_magento(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """Integrate with Magento platform."""
        try:
            # Validate required credentials
            required_credentials = ["access_token", "store_url"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required Magento credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            store_url = request.api_credentials["store_url"]
            access_token = request.api_credentials["access_token"]
            
            # Ensure proper URL format
            if not store_url.startswith("http"):
                store_url = f"https://{store_url}"
            if not store_url.endswith("/"):
                store_url = f"{store_url}/"
            
            api_url = f"{store_url}rest/V1/store/storeConfigs"
            
            # Test connection
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        store_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="V1",
                            integration_config={
                                "api_version": "V1",
                                "store_url": store_url,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 100,  # Magento rate limit
                                "store_configs": store_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "store_name": store_data[0].get("store_name") if store_data else None,
                                "store_code": store_data[0].get("store_code") if store_data else None,
                                "currency": store_data[0].get("base_currency_code") if store_data else None,
                                "timezone": store_data[0].get("timezone") if store_data else None,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="Magento integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to Magento API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("Magento integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="Magento integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_bigcommerce(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """Integrate with BigCommerce platform."""
        try:
            # Validate required credentials
            required_credentials = ["client_id", "access_token", "store_hash"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required BigCommerce credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            store_hash = request.api_credentials["store_hash"]
            access_token = request.api_credentials["access_token"]
            
            api_url = f"https://api.bigcommerce.com/stores/{store_hash}/v2/store"
            
            # Test connection
            headers = {
                "X-Auth-Token": access_token,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        store_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="v2",
                            integration_config={
                                "api_version": "v2",
                                "store_hash": store_hash,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 400,  # BigCommerce rate limit
                                "store_info": store_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "store_name": store_data.get("store_name"),
                                "store_email": store_data.get("store_email"),
                                "currency": store_data.get("currency"),
                                "timezone": store_data.get("timezone"),
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="BigCommerce integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to BigCommerce API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("BigCommerce integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="BigCommerce integration failed",
                errors=[str(e)]
            )
    
    async def _integrate_prestashop(self, request: EcommerceIntegrationRequest) -> IntegrationResponse:
        """Integrate with PrestaShop platform."""
        try:
            # Validate required credentials
            required_credentials = ["api_key", "store_url"]
            missing_credentials = [cred for cred in required_credentials if cred not in request.api_credentials]
            
            if missing_credentials:
                return IntegrationResponse(
                    success=False,
                    message="Missing required PrestaShop credentials",
                    errors=[f"Missing credentials: {', '.join(missing_credentials)}"]
                )
            
            # Test API connection
            store_url = request.api_credentials["store_url"]
            api_key = request.api_credentials["api_key"]
            
            # Ensure proper URL format
            if not store_url.startswith("http"):
                store_url = f"https://{store_url}"
            if not store_url.endswith("/"):
                store_url = f"{store_url}/"
            
            api_url = f"{store_url}api/shops"
            
            # Test connection
            params = {"ws_key": api_key, "output_format": "JSON"}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    api_url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        shop_data = await response.json()
                        
                        # Create integration platform
                        platform = IntegrationPlatform(
                            platform_name=request.platform_name,
                            platform_type=request.platform_type,
                            platform_version="1.7",
                            integration_config={
                                "api_version": "1.7",
                                "store_url": store_url,
                                "webhook_events": request.webhook_events,
                                "rate_limit": 50,  # PrestaShop rate limit
                                "shop_info": shop_data,
                            },
                            credentials=request.api_credentials,
                            sync_frequency_minutes=request.sync_frequency_minutes,
                            platform_data={
                                "shop_name": shop_data.get("shops", [{}])[0].get("name") if shop_data.get("shops") else None,
                                "shop_url": shop_data.get("shops", [{}])[0].get("url") if shop_data.get("shops") else None,
                                "currency": shop_data.get("shops", [{}])[0].get("currency") if shop_data.get("shops") else None,
                            }
                        )
                        
                        return IntegrationResponse(
                            success=True,
                            message="PrestaShop integration successful",
                            data=platform.model_dump()
                        )
                    else:
                        error_text = await response.text()
                        return IntegrationResponse(
                            success=False,
                            message="Failed to connect to PrestaShop API",
                            errors=[f"HTTP {response.status}: {error_text}"]
                        )
                        
        except Exception as e:
            self.logger.error("PrestaShop integration failed", error=str(e))
            return IntegrationResponse(
                success=False,
                message="PrestaShop integration failed",
                errors=[str(e)]
            )
    
    async def get_supported_platforms(self) -> List[Dict[str, Any]]:
        """Get list of supported e-commerce platforms."""
        platforms = []
        for platform_key, integration_func in self.supported_platforms.items():
            platforms.append({
                "platform_key": platform_key,
                "platform_name": platform_key.replace("_", " ").title(),
                "supported": True,
                "integration_function": integration_func.__name__,
            })
        
        return platforms
    
    async def validate_platform_credentials(self, platform_name: str, credentials: Dict[str, str]) -> IntegrationResponse:
        """
        Validate platform credentials without creating integration.
        
        Args:
            platform_name: Name of the platform
            credentials: Platform credentials
            
        Returns:
            Validation response
        """
        try:
            # Create a temporary request for validation
            request = EcommerceIntegrationRequest(
                platform_name=platform_name,
                api_credentials=credentials,
                integration_config={},
                webhook_events=[],
                sync_frequency_minutes=60,
            )
            
            # Test integration without saving
            result = await self.integrate_ecommerce_platform(request)
            
            if result.success:
                return IntegrationResponse(
                    success=True,
                    message="Credentials validated successfully",
                    data={"validated": True, "platform": platform_name}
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
