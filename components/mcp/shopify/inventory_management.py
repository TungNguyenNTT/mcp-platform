"""
Shopify Inventory Management Service

This module contains business logic for managing Shopify inventory,
including synchronization, updates, and tracking operations.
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
    ShopifyInventory,
    InventoryManagementRequest,
    ShopifyResponse,
    ShopifyListResponse,
)

logger = structlog.get_logger(__name__)


class InventoryManagementService:
    """Service for managing Shopify inventory."""
    
    def __init__(self, api_base_url: str = "https://api.shopify.com"):
        """Initialize inventory management service."""
        self.api_base_url = api_base_url
        self.logger = logger.bind(service="inventory_management")
    
    async def get_inventory_levels(
        self,
        store_domain: str,
        access_token: str,
        inventory_item_ids: Optional[List[int]] = None,
        location_ids: Optional[List[int]] = None
    ) -> ShopifyResponse:
        """Get inventory levels from Shopify."""
        try:
            self.logger.info("Getting Shopify inventory levels")
            
            # Build query parameters
            params = {}
            if inventory_item_ids:
                params["inventory_item_ids"] = ",".join(map(str, inventory_item_ids))
            if location_ids:
                params["location_ids"] = ",".join(map(str, location_ids))
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/inventory_levels.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    inventory_levels = data.get("inventory_levels", [])
                    
                    # Process inventory levels
                    processed_levels = []
                    for level in inventory_levels:
                        processed_levels.append({
                            "inventory_item_id": level["inventory_item_id"],
                            "location_id": level["location_id"],
                            "available": level["available"],
                            "updated_at": level["updated_at"]
                        })
                    
                    return ShopifyResponse(
                        success=True,
                        message="Inventory levels retrieved successfully",
                        data={
                            "inventory_levels": processed_levels,
                            "total_levels": len(processed_levels)
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get inventory levels: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify inventory levels", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get inventory levels: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_inventory_level(
        self,
        store_domain: str,
        access_token: str,
        inventory_item_id: int,
        location_id: int,
        available: int,
        disconnect_if_necessary: bool = False
    ) -> ShopifyResponse:
        """Update inventory level in Shopify."""
        try:
            self.logger.info("Updating Shopify inventory level", 
                           inventory_item_id=inventory_item_id, 
                           location_id=location_id)
            
            # Prepare inventory level data
            inventory_level = {
                "location_id": location_id,
                "inventory_item_id": inventory_item_id,
                "available": available,
                "disconnect_if_necessary": disconnect_if_necessary
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/inventory_levels/set.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=inventory_level,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    level_result = response.json()["inventory_level"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Inventory level updated successfully",
                        data={
                            "inventory_item_id": level_result["inventory_item_id"],
                            "location_id": level_result["location_id"],
                            "available": level_result["available"],
                            "updated_at": level_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update inventory level: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify inventory level", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update inventory level: {str(e)}",
                errors=[str(e)]
            )
    
    async def adjust_inventory_level(
        self,
        store_domain: str,
        access_token: str,
        inventory_item_id: int,
        location_id: int,
        quantity_adjustment: int,
        reason: str = "other"
    ) -> ShopifyResponse:
        """Adjust inventory level in Shopify."""
        try:
            self.logger.info("Adjusting Shopify inventory level", 
                           inventory_item_id=inventory_item_id, 
                           location_id=location_id,
                           adjustment=quantity_adjustment)
            
            # Prepare inventory adjustment data
            inventory_adjustment = {
                "location_id": location_id,
                "inventory_item_id": inventory_item_id,
                "quantity_adjustment": quantity_adjustment,
                "reason": reason
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/inventory_levels/adjust.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=inventory_adjustment,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    level_result = response.json()["inventory_level"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Inventory level adjusted successfully",
                        data={
                            "inventory_item_id": level_result["inventory_item_id"],
                            "location_id": level_result["location_id"],
                            "available": level_result["available"],
                            "quantity_adjustment": quantity_adjustment,
                            "updated_at": level_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to adjust inventory level: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to adjust Shopify inventory level", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to adjust inventory level: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_product_variants(
        self,
        store_domain: str,
        access_token: str,
        product_id: int
    ) -> ShopifyResponse:
        """Get product variants from Shopify."""
        try:
            self.logger.info("Getting Shopify product variants", product_id=product_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/products/{product_id}/variants.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    variants = data.get("variants", [])
                    
                    # Process variants
                    processed_variants = []
                    for variant in variants:
                        processed_variants.append({
                            "variant_id": variant["id"],
                            "product_id": variant["product_id"],
                            "title": variant["title"],
                            "sku": variant.get("sku", ""),
                            "price": variant["price"],
                            "compare_at_price": variant.get("compare_at_price"),
                            "inventory_quantity": variant.get("inventory_quantity", 0),
                            "inventory_item_id": variant.get("inventory_item_id"),
                            "inventory_management": variant.get("inventory_management"),
                            "inventory_policy": variant.get("inventory_policy"),
                            "fulfillment_service": variant.get("fulfillment_service"),
                            "created_at": variant["created_at"],
                            "updated_at": variant["updated_at"]
                        })
                    
                    return ShopifyResponse(
                        success=True,
                        message="Product variants retrieved successfully",
                        data={
                            "variants": processed_variants,
                            "total_variants": len(processed_variants)
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get product variants: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify product variants", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get product variants: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_product_variant(
        self,
        store_domain: str,
        access_token: str,
        variant_id: int,
        variant_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Update a product variant in Shopify."""
        try:
            self.logger.info("Updating Shopify product variant", variant_id=variant_id)
            
            # Prepare variant data
            shopify_variant = {
                "variant": {
                    "id": variant_id,
                    "price": variant_data.get("price"),
                    "compare_at_price": variant_data.get("compare_at_price"),
                    "sku": variant_data.get("sku"),
                    "inventory_quantity": variant_data.get("inventory_quantity"),
                    "inventory_management": variant_data.get("inventory_management"),
                    "inventory_policy": variant_data.get("inventory_policy"),
                    "fulfillment_service": variant_data.get("fulfillment_service")
                }
            }
            
            # Remove None values
            shopify_variant["variant"] = {
                k: v for k, v in shopify_variant["variant"].items() 
                if v is not None
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{store_domain}/admin/api/2023-10/variants/{variant_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_variant,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    variant_result = response.json()["variant"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Product variant updated successfully",
                        data={
                            "variant_id": variant_result["id"],
                            "product_id": variant_result["product_id"],
                            "title": variant_result["title"],
                            "sku": variant_result.get("sku", ""),
                            "price": variant_result["price"],
                            "inventory_quantity": variant_result.get("inventory_quantity", 0),
                            "updated_at": variant_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update product variant: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify product variant", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update product variant: {str(e)}",
                errors=[str(e)]
            )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def sync_shopify_inventory(
        self,
        store_domain: str,
        access_token: str,
        product_ids: Optional[List[int]] = None
    ) -> ShopifyResponse:
        """Sync inventory from Shopify."""
        try:
            self.logger.info("Syncing Shopify inventory", store_domain=store_domain)
            
            # Get all products if no specific product IDs provided
            if not product_ids:
                # First get all products
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        f"https://{store_domain}/admin/api/2023-10/products.json",
                        headers={
                            "X-Shopify-Access-Token": access_token,
                            "Content-Type": "application/json"
                        },
                        params={"limit": 250},
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        products = data.get("products", [])
                        product_ids = [product["id"] for product in products]
                    else:
                        return ShopifyResponse(
                            success=False,
                            message="Failed to get products for inventory sync",
                            errors=["Failed to get products"]
                        )
            
            # Get inventory levels for all products
            inventory_data = []
            for product_id in product_ids:
                # Get variants for each product
                variants_response = await self.get_product_variants(
                    store_domain=store_domain,
                    access_token=access_token,
                    product_id=product_id
                )
                
                if variants_response.success:
                    for variant in variants_response.data["variants"]:
                        if variant.get("inventory_item_id"):
                            # Get inventory levels for this variant
                            levels_response = await self.get_inventory_levels(
                                store_domain=store_domain,
                                access_token=access_token,
                                inventory_item_ids=[variant["inventory_item_id"]]
                            )
                            
                            if levels_response.success:
                                for level in levels_response.data["inventory_levels"]:
                                    inventory_data.append({
                                        "product_id": product_id,
                                        "variant_id": variant["variant_id"],
                                        "inventory_item_id": variant["inventory_item_id"],
                                        "sku": variant["sku"],
                                        "location_id": level["location_id"],
                                        "available": level["available"],
                                        "price": variant["price"],
                                        "compare_at_price": variant.get("compare_at_price"),
                                        "updated_at": level["updated_at"]
                                    })
                
                # Add delay to respect rate limits
                await asyncio.sleep(0.2)
            
            return ShopifyResponse(
                success=True,
                message=f"Inventory synced successfully for {len(inventory_data)} items",
                data={
                    "inventory_items": inventory_data,
                    "total_items": len(inventory_data)
                }
            )
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify inventory", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to sync inventory: {str(e)}",
                errors=[str(e)]
            )
