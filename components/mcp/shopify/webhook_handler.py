"""
Shopify Webhook Handler Service

This module contains business logic for managing Shopify webhooks,
including creation, updates, deletion, and event handling.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    ShopifyWebhook,
    WebhookManagementRequest,
    ShopifyResponse,
    ShopifyListResponse,
)

logger = structlog.get_logger(__name__)


class WebhookHandlerService:
    """Service for managing Shopify webhooks."""
    
    def __init__(self, api_base_url: str = "https://api.shopify.com"):
        """Initialize webhook handler service."""
        self.api_base_url = api_base_url
        self.logger = logger.bind(service="webhook_handler")
    
    async def create_shopify_webhook(
        self,
        store_domain: str,
        access_token: str,
        webhook_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Create a new webhook in Shopify."""
        try:
            self.logger.info("Creating Shopify webhook", store_domain=store_domain)
            
            # Prepare webhook data for Shopify API
            shopify_webhook = {
                "webhook": {
                    "topic": webhook_data.get("topic", ""),
                    "address": webhook_data.get("address", ""),
                    "format": webhook_data.get("format", "json"),
                    "api_version": webhook_data.get("api_version", "2023-10")
                }
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/webhooks.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_webhook,
                    timeout=30.0
                )
                
                if response.status_code == 201:
                    webhook_result = response.json()["webhook"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Webhook created successfully",
                        data={
                            "webhook_id": webhook_result["id"],
                            "topic": webhook_result["topic"],
                            "address": webhook_result["address"],
                            "format": webhook_result["format"],
                            "api_version": webhook_result["api_version"],
                            "created_at": webhook_result["created_at"],
                            "updated_at": webhook_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to create webhook: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to create Shopify webhook", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to create webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_shopify_webhook(
        self,
        store_domain: str,
        access_token: str,
        webhook_id: int,
        webhook_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Update an existing webhook in Shopify."""
        try:
            self.logger.info("Updating Shopify webhook", webhook_id=webhook_id)
            
            # Prepare webhook data for Shopify API
            shopify_webhook = {
                "webhook": {
                    "id": webhook_id,
                    "topic": webhook_data.get("topic"),
                    "address": webhook_data.get("address"),
                    "format": webhook_data.get("format"),
                    "api_version": webhook_data.get("api_version")
                }
            }
            
            # Remove None values
            shopify_webhook["webhook"] = {
                k: v for k, v in shopify_webhook["webhook"].items() 
                if v is not None
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{store_domain}/admin/api/2023-10/webhooks/{webhook_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_webhook,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    webhook_result = response.json()["webhook"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Webhook updated successfully",
                        data={
                            "webhook_id": webhook_result["id"],
                            "topic": webhook_result["topic"],
                            "address": webhook_result["address"],
                            "format": webhook_result["format"],
                            "api_version": webhook_result["api_version"],
                            "updated_at": webhook_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update webhook: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify webhook", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_shopify_webhook(
        self,
        store_domain: str,
        access_token: str,
        webhook_id: int
    ) -> ShopifyResponse:
        """Get a webhook from Shopify."""
        try:
            self.logger.info("Getting Shopify webhook", webhook_id=webhook_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/webhooks/{webhook_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    webhook_result = response.json()["webhook"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Webhook retrieved successfully",
                        data={
                            "webhook_id": webhook_result["id"],
                            "topic": webhook_result["topic"],
                            "address": webhook_result["address"],
                            "format": webhook_result["format"],
                            "api_version": webhook_result["api_version"],
                            "created_at": webhook_result["created_at"],
                            "updated_at": webhook_result["updated_at"]
                        }
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Webhook not found",
                        errors=["Webhook not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get webhook: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify webhook", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def delete_shopify_webhook(
        self,
        store_domain: str,
        access_token: str,
        webhook_id: int
    ) -> ShopifyResponse:
        """Delete a webhook from Shopify."""
        try:
            self.logger.info("Deleting Shopify webhook", webhook_id=webhook_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"https://{store_domain}/admin/api/2023-10/webhooks/{webhook_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return ShopifyResponse(
                        success=True,
                        message="Webhook deleted successfully",
                        data={"webhook_id": webhook_id}
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Webhook not found",
                        errors=["Webhook not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to delete webhook: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to delete Shopify webhook", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to delete webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def list_shopify_webhooks(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 50,
        page: int = 1,
        topic: Optional[str] = None
    ) -> ShopifyListResponse:
        """List webhooks from Shopify."""
        try:
            self.logger.info("Listing Shopify webhooks", limit=limit, page=page)
            
            # Build query parameters
            params = {
                "limit": min(limit, 250),  # Shopify max limit is 250
                "page": page
            }
            
            if topic:
                params["topic"] = topic
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/webhooks.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    webhooks = data.get("webhooks", [])
                    
                    # Process webhooks
                    processed_webhooks = []
                    for webhook in webhooks:
                        processed_webhooks.append({
                            "webhook_id": webhook["id"],
                            "topic": webhook["topic"],
                            "address": webhook["address"],
                            "format": webhook["format"],
                            "api_version": webhook["api_version"],
                            "created_at": webhook["created_at"],
                            "updated_at": webhook["updated_at"]
                        })
                    
                    # Check if there are more pages
                    has_next = len(webhooks) == params["limit"]
                    
                    return ShopifyListResponse(
                        items=processed_webhooks,
                        total_count=len(processed_webhooks),  # This would need pagination info from headers
                        page=page,
                        page_size=params["limit"],
                        has_next=has_next
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyListResponse(
                        items=[],
                        total_count=0,
                        page=page,
                        page_size=params["limit"],
                        has_next=False
                    )
                    
        except Exception as e:
            self.logger.error("Failed to list Shopify webhooks", error=str(e))
            return ShopifyListResponse(
                items=[],
                total_count=0,
                page=page,
                page_size=limit,
                has_next=False
            )
    
    async def verify_webhook_signature(
        self,
        payload: str,
        signature: str,
        webhook_secret: str
    ) -> bool:
        """Verify webhook signature for security."""
        try:
            import hmac
            import hashlib
            
            # Calculate expected signature
            expected_signature = hmac.new(
                webhook_secret.encode('utf-8'),
                payload.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            # Compare signatures
            return hmac.compare_digest(signature, expected_signature)
            
        except Exception as e:
            self.logger.error("Failed to verify webhook signature", error=str(e))
            return False
    
    async def process_webhook_event(
        self,
        webhook_data: Dict[str, Any],
        webhook_topic: str
    ) -> ShopifyResponse:
        """Process incoming webhook event."""
        try:
            self.logger.info("Processing webhook event", topic=webhook_topic)
            
            # Process based on webhook topic
            if webhook_topic == "orders/create":
                return await self._process_order_created(webhook_data)
            elif webhook_topic == "orders/updated":
                return await self._process_order_updated(webhook_data)
            elif webhook_topic == "orders/paid":
                return await self._process_order_paid(webhook_data)
            elif webhook_topic == "orders/cancelled":
                return await self._process_order_cancelled(webhook_data)
            elif webhook_topic == "products/create":
                return await self._process_product_created(webhook_data)
            elif webhook_topic == "products/update":
                return await self._process_product_updated(webhook_data)
            elif webhook_topic == "customers/create":
                return await self._process_customer_created(webhook_data)
            elif webhook_topic == "customers/update":
                return await self._process_customer_updated(webhook_data)
            else:
                return ShopifyResponse(
                    success=True,
                    message=f"Webhook event processed: {webhook_topic}",
                    data={"topic": webhook_topic, "processed": True}
                )
                
        except Exception as e:
            self.logger.error("Failed to process webhook event", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to process webhook event: {str(e)}",
                errors=[str(e)]
            )
    
    async def _process_order_created(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process order created webhook."""
        order = webhook_data.get("order", {})
        return ShopifyResponse(
            success=True,
            message="Order created webhook processed",
            data={
                "order_id": order.get("id"),
                "order_number": order.get("name"),
                "total_price": order.get("total_price"),
                "currency": order.get("currency"),
                "status": order.get("financial_status")
            }
        )
    
    async def _process_order_updated(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process order updated webhook."""
        order = webhook_data.get("order", {})
        return ShopifyResponse(
            success=True,
            message="Order updated webhook processed",
            data={
                "order_id": order.get("id"),
                "order_number": order.get("name"),
                "status": order.get("financial_status"),
                "fulfillment_status": order.get("fulfillment_status")
            }
        )
    
    async def _process_order_paid(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process order paid webhook."""
        order = webhook_data.get("order", {})
        return ShopifyResponse(
            success=True,
            message="Order paid webhook processed",
            data={
                "order_id": order.get("id"),
                "order_number": order.get("name"),
                "total_price": order.get("total_price"),
                "currency": order.get("currency")
            }
        )
    
    async def _process_order_cancelled(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process order cancelled webhook."""
        order = webhook_data.get("order", {})
        return ShopifyResponse(
            success=True,
            message="Order cancelled webhook processed",
            data={
                "order_id": order.get("id"),
                "order_number": order.get("name"),
                "cancel_reason": order.get("cancel_reason")
            }
        )
    
    async def _process_product_created(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process product created webhook."""
        product = webhook_data.get("product", {})
        return ShopifyResponse(
            success=True,
            message="Product created webhook processed",
            data={
                "product_id": product.get("id"),
                "title": product.get("title"),
                "handle": product.get("handle"),
                "status": product.get("status")
            }
        )
    
    async def _process_product_updated(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process product updated webhook."""
        product = webhook_data.get("product", {})
        return ShopifyResponse(
            success=True,
            message="Product updated webhook processed",
            data={
                "product_id": product.get("id"),
                "title": product.get("title"),
                "handle": product.get("handle"),
                "status": product.get("status")
            }
        )
    
    async def _process_customer_created(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process customer created webhook."""
        customer = webhook_data.get("customer", {})
        return ShopifyResponse(
            success=True,
            message="Customer created webhook processed",
            data={
                "customer_id": customer.get("id"),
                "email": customer.get("email"),
                "first_name": customer.get("first_name"),
                "last_name": customer.get("last_name")
            }
        )
    
    async def _process_customer_updated(self, webhook_data: Dict[str, Any]) -> ShopifyResponse:
        """Process customer updated webhook."""
        customer = webhook_data.get("customer", {})
        return ShopifyResponse(
            success=True,
            message="Customer updated webhook processed",
            data={
                "customer_id": customer.get("id"),
                "email": customer.get("email"),
                "first_name": customer.get("first_name"),
                "last_name": customer.get("last_name")
            }
        )
