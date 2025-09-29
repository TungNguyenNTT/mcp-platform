"""
Shopify Product Management Service

This module contains business logic for managing Shopify products,
including creation, updates, retrieval, and synchronization.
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
    ShopifyProduct,
    ProductManagementRequest,
    ShopifyResponse,
    ShopifyListResponse,
)

logger = structlog.get_logger(__name__)


class ProductManagementService:
    """Service for managing Shopify products."""
    
    def __init__(self, api_base_url: str = "https://api.shopify.com"):
        """Initialize product management service."""
        self.api_base_url = api_base_url
        self.logger = logger.bind(service="product_management")
    
    async def create_shopify_product(
        self,
        store_domain: str,
        access_token: str,
        product_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Create a new product in Shopify."""
        try:
            self.logger.info("Creating Shopify product", store_domain=store_domain)
            
            # Prepare product data for Shopify API
            shopify_product = {
                "product": {
                    "title": product_data.get("title", ""),
                    "body_html": product_data.get("description", ""),
                    "vendor": product_data.get("vendor", ""),
                    "product_type": product_data.get("product_type", ""),
                    "tags": product_data.get("tags", ""),
                    "status": product_data.get("status", "active"),
                    "variants": product_data.get("variants", [{
                        "price": product_data.get("price", "0.00"),
                        "sku": product_data.get("sku", ""),
                        "inventory_quantity": product_data.get("inventory_quantity", 0)
                    }])
                }
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/products.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_product,
                    timeout=30.0
                )
                
                if response.status_code == 201:
                    product_result = response.json()["product"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Product created successfully",
                        data={
                            "shopify_product_id": product_result["id"],
                            "title": product_result["title"],
                            "handle": product_result["handle"],
                            "status": product_result["status"],
                            "created_at": product_result["created_at"],
                            "updated_at": product_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to create product: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to create Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to create product: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_shopify_product(
        self,
        store_domain: str,
        access_token: str,
        product_id: int,
        product_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Update an existing product in Shopify."""
        try:
            self.logger.info("Updating Shopify product", product_id=product_id)
            
            # Prepare product data for Shopify API
            shopify_product = {
                "product": {
                    "id": product_id,
                    "title": product_data.get("title"),
                    "body_html": product_data.get("description"),
                    "vendor": product_data.get("vendor"),
                    "product_type": product_data.get("product_type"),
                    "tags": product_data.get("tags"),
                    "status": product_data.get("status")
                }
            }
            
            # Remove None values
            shopify_product["product"] = {
                k: v for k, v in shopify_product["product"].items() 
                if v is not None
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{store_domain}/admin/api/2023-10/products/{product_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_product,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    product_result = response.json()["product"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Product updated successfully",
                        data={
                            "shopify_product_id": product_result["id"],
                            "title": product_result["title"],
                            "handle": product_result["handle"],
                            "status": product_result["status"],
                            "updated_at": product_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update product: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update product: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_shopify_product(
        self,
        store_domain: str,
        access_token: str,
        product_id: int
    ) -> ShopifyResponse:
        """Get a product from Shopify."""
        try:
            self.logger.info("Getting Shopify product", product_id=product_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/products/{product_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    product_result = response.json()["product"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Product retrieved successfully",
                        data={
                            "shopify_product_id": product_result["id"],
                            "title": product_result["title"],
                            "handle": product_result["handle"],
                            "description": product_result.get("body_html", ""),
                            "vendor": product_result.get("vendor", ""),
                            "product_type": product_result.get("product_type", ""),
                            "tags": product_result.get("tags", "").split(",") if product_result.get("tags") else [],
                            "status": product_result["status"],
                            "created_at": product_result["created_at"],
                            "updated_at": product_result["updated_at"],
                            "variants": product_result.get("variants", [])
                        }
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Product not found",
                        errors=["Product not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get product: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get product: {str(e)}",
                errors=[str(e)]
            )
    
    async def delete_shopify_product(
        self,
        store_domain: str,
        access_token: str,
        product_id: int
    ) -> ShopifyResponse:
        """Delete a product from Shopify."""
        try:
            self.logger.info("Deleting Shopify product", product_id=product_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"https://{store_domain}/admin/api/2023-10/products/{product_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return ShopifyResponse(
                        success=True,
                        message="Product deleted successfully",
                        data={"shopify_product_id": product_id}
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Product not found",
                        errors=["Product not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to delete product: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to delete Shopify product", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to delete product: {str(e)}",
                errors=[str(e)]
            )
    
    async def list_shopify_products(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 50,
        page: int = 1,
        status: Optional[str] = None,
        product_type: Optional[str] = None
    ) -> ShopifyListResponse:
        """List products from Shopify."""
        try:
            self.logger.info("Listing Shopify products", limit=limit, page=page)
            
            # Build query parameters
            params = {
                "limit": min(limit, 250),  # Shopify max limit is 250
                "page": page
            }
            
            if status:
                params["status"] = status
            if product_type:
                params["product_type"] = product_type
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/products.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    products = data.get("products", [])
                    
                    # Process products
                    processed_products = []
                    for product in products:
                        processed_products.append({
                            "shopify_product_id": product["id"],
                            "title": product["title"],
                            "handle": product["handle"],
                            "description": product.get("body_html", ""),
                            "vendor": product.get("vendor", ""),
                            "product_type": product.get("product_type", ""),
                            "tags": product.get("tags", "").split(",") if product.get("tags") else [],
                            "status": product["status"],
                            "created_at": product["created_at"],
                            "updated_at": product["updated_at"],
                            "variants_count": len(product.get("variants", []))
                        })
                    
                    # Check if there are more pages
                    has_next = len(products) == params["limit"]
                    
                    return ShopifyListResponse(
                        items=processed_products,
                        total_count=len(processed_products),  # This would need pagination info from headers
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
            self.logger.error("Failed to list Shopify products", error=str(e))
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
    async def sync_shopify_products(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 250
    ) -> ShopifyResponse:
        """Sync all products from Shopify."""
        try:
            self.logger.info("Syncing Shopify products", store_domain=store_domain)
            
            all_products = []
            page = 1
            
            while True:
                # Get products for current page
                list_response = await self.list_shopify_products(
                    store_domain=store_domain,
                    access_token=access_token,
                    limit=limit,
                    page=page
                )
                
                if not list_response.items:
                    break
                
                all_products.extend(list_response.items)
                
                if not list_response.has_next:
                    break
                
                page += 1
                
                # Add delay to respect rate limits
                await asyncio.sleep(0.5)
            
            return ShopifyResponse(
                success=True,
                message=f"Synced {len(all_products)} products successfully",
                data={
                    "products_synced": len(all_products),
                    "products": all_products
                }
            )
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify products", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to sync products: {str(e)}",
                errors=[str(e)]
            )
