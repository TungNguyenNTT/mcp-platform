"""
Shopify Order Processing Service

This module contains business logic for processing Shopify orders,
including retrieval, updates, fulfillment, and cancellation.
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
    ShopifyOrder,
    OrderProcessingRequest,
    ShopifyResponse,
    ShopifyListResponse,
)

logger = structlog.get_logger(__name__)


class OrderProcessingService:
    """Service for processing Shopify orders."""
    
    def __init__(self, api_base_url: str = "https://api.shopify.com"):
        """Initialize order processing service."""
        self.api_base_url = api_base_url
        self.logger = logger.bind(service="order_processing")
    
    async def get_shopify_order(
        self,
        store_domain: str,
        access_token: str,
        order_id: int
    ) -> ShopifyResponse:
        """Get an order from Shopify."""
        try:
            self.logger.info("Getting Shopify order", order_id=order_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/orders/{order_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    order_result = response.json()["order"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Order retrieved successfully",
                        data={
                            "shopify_order_id": order_result["id"],
                            "order_number": order_result["name"],
                            "customer_email": order_result.get("email", ""),
                            "total_price": order_result["total_price"],
                            "currency": order_result["currency"],
                            "status": order_result["financial_status"],
                            "fulfillment_status": order_result.get("fulfillment_status", "unfulfilled"),
                            "created_at": order_result["created_at"],
                            "updated_at": order_result["updated_at"],
                            "line_items": order_result.get("line_items", []),
                            "shipping_address": order_result.get("shipping_address", {}),
                            "billing_address": order_result.get("billing_address", {})
                        }
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Order not found",
                        errors=["Order not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get order: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify order", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get order: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_shopify_order(
        self,
        store_domain: str,
        access_token: str,
        order_id: int,
        order_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Update an existing order in Shopify."""
        try:
            self.logger.info("Updating Shopify order", order_id=order_id)
            
            # Prepare order data for Shopify API
            shopify_order = {
                "order": {
                    "id": order_id,
                    "note": order_data.get("note"),
                    "tags": order_data.get("tags"),
                    "financial_status": order_data.get("financial_status"),
                    "fulfillment_status": order_data.get("fulfillment_status")
                }
            }
            
            # Remove None values
            shopify_order["order"] = {
                k: v for k, v in shopify_order["order"].items() 
                if v is not None
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{store_domain}/admin/api/2023-10/orders/{order_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_order,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    order_result = response.json()["order"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Order updated successfully",
                        data={
                            "shopify_order_id": order_result["id"],
                            "order_number": order_result["name"],
                            "status": order_result["financial_status"],
                            "fulfillment_status": order_result.get("fulfillment_status", "unfulfilled"),
                            "updated_at": order_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update order: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify order", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update order: {str(e)}",
                errors=[str(e)]
            )
    
    async def fulfill_shopify_order(
        self,
        store_domain: str,
        access_token: str,
        order_id: int,
        fulfillment_data: Optional[Dict[str, Any]] = None
    ) -> ShopifyResponse:
        """Fulfill an order in Shopify."""
        try:
            self.logger.info("Fulfilling Shopify order", order_id=order_id)
            
            # Prepare fulfillment data
            fulfillment = {
                "fulfillment": {
                    "order_id": order_id,
                    "status": "success",
                    "tracking_company": fulfillment_data.get("tracking_company", ""),
                    "tracking_number": fulfillment_data.get("tracking_number", ""),
                    "tracking_url": fulfillment_data.get("tracking_url", ""),
                    "notify_customer": fulfillment_data.get("notify_customer", True)
                }
            } if fulfillment_data else {
                "fulfillment": {
                    "order_id": order_id,
                    "status": "success",
                    "notify_customer": True
                }
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/orders/{order_id}/fulfillments.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=fulfillment,
                    timeout=30.0
                )
                
                if response.status_code == 201:
                    fulfillment_result = response.json()["fulfillment"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Order fulfilled successfully",
                        data={
                            "shopify_order_id": order_id,
                            "fulfillment_id": fulfillment_result["id"],
                            "status": fulfillment_result["status"],
                            "tracking_number": fulfillment_result.get("tracking_number", ""),
                            "created_at": fulfillment_result["created_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to fulfill order: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to fulfill Shopify order", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to fulfill order: {str(e)}",
                errors=[str(e)]
            )
    
    async def cancel_shopify_order(
        self,
        store_domain: str,
        access_token: str,
        order_id: int,
        reason: str = "other",
        email: bool = True,
        refund: bool = False
    ) -> ShopifyResponse:
        """Cancel an order in Shopify."""
        try:
            self.logger.info("Cancelling Shopify order", order_id=order_id)
            
            # Prepare cancellation data
            cancellation = {
                "order": {
                    "id": order_id,
                    "cancel_reason": reason,
                    "email": email,
                    "refund": refund
                }
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/orders/{order_id}/cancel.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=cancellation,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    order_result = response.json()["order"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Order cancelled successfully",
                        data={
                            "shopify_order_id": order_result["id"],
                            "order_number": order_result["name"],
                            "cancelled_at": order_result["cancelled_at"],
                            "cancel_reason": order_result["cancel_reason"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to cancel order: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to cancel Shopify order", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to cancel order: {str(e)}",
                errors=[str(e)]
            )
    
    async def list_shopify_orders(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 50,
        page: int = 1,
        status: Optional[str] = None,
        fulfillment_status: Optional[str] = None,
        created_at_min: Optional[str] = None,
        created_at_max: Optional[str] = None
    ) -> ShopifyListResponse:
        """List orders from Shopify."""
        try:
            self.logger.info("Listing Shopify orders", limit=limit, page=page)
            
            # Build query parameters
            params = {
                "limit": min(limit, 250),  # Shopify max limit is 250
                "page": page
            }
            
            if status:
                params["financial_status"] = status
            if fulfillment_status:
                params["fulfillment_status"] = fulfillment_status
            if created_at_min:
                params["created_at_min"] = created_at_min
            if created_at_max:
                params["created_at_max"] = created_at_max
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/orders.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    orders = data.get("orders", [])
                    
                    # Process orders
                    processed_orders = []
                    for order in orders:
                        processed_orders.append({
                            "shopify_order_id": order["id"],
                            "order_number": order["name"],
                            "customer_email": order.get("email", ""),
                            "total_price": order["total_price"],
                            "currency": order["currency"],
                            "status": order["financial_status"],
                            "fulfillment_status": order.get("fulfillment_status", "unfulfilled"),
                            "created_at": order["created_at"],
                            "updated_at": order["updated_at"],
                            "line_items_count": len(order.get("line_items", [])),
                            "customer_id": order.get("customer", {}).get("id") if order.get("customer") else None
                        })
                    
                    # Check if there are more pages
                    has_next = len(orders) == params["limit"]
                    
                    return ShopifyListResponse(
                        items=processed_orders,
                        total_count=len(processed_orders),  # This would need pagination info from headers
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
            self.logger.error("Failed to list Shopify orders", error=str(e))
            return ShopifyListResponse(
                items=[],
                total_count=0,
                page=page,
                page_size=limit,
                has_next=False
            )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def sync_shopify_orders(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 250,
        created_at_min: Optional[str] = None
    ) -> ShopifyResponse:
        """Sync orders from Shopify."""
        try:
            self.logger.info("Syncing Shopify orders", store_domain=store_domain)
            
            all_orders = []
            page = 1
            
            while True:
                # Get orders for current page
                list_response = await self.list_shopify_orders(
                    store_domain=store_domain,
                    access_token=access_token,
                    limit=limit,
                    page=page,
                    created_at_min=created_at_min
                )
                
                if not list_response.items:
                    break
                
                all_orders.extend(list_response.items)
                
                if not list_response.has_next:
                    break
                
                page += 1
                
                # Add delay to respect rate limits
                await asyncio.sleep(0.5)
            
            return ShopifyResponse(
                success=True,
                message=f"Synced {len(all_orders)} orders successfully",
                data={
                    "orders_synced": len(all_orders),
                    "orders": all_orders
                }
            )
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify orders", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to sync orders: {str(e)}",
                errors=[str(e)]
            )
