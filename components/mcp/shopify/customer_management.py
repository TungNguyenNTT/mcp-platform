"""
Shopify Customer Management Service

This module contains business logic for managing Shopify customers,
including creation, updates, retrieval, and search operations.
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
    ShopifyCustomer,
    CustomerManagementRequest,
    ShopifyResponse,
    ShopifyListResponse,
)

logger = structlog.get_logger(__name__)


class CustomerManagementService:
    """Service for managing Shopify customers."""
    
    def __init__(self, api_base_url: str = "https://api.shopify.com"):
        """Initialize customer management service."""
        self.api_base_url = api_base_url
        self.logger = logger.bind(service="customer_management")
    
    async def create_shopify_customer(
        self,
        store_domain: str,
        access_token: str,
        customer_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Create a new customer in Shopify."""
        try:
            self.logger.info("Creating Shopify customer", store_domain=store_domain)
            
            # Prepare customer data for Shopify API
            shopify_customer = {
                "customer": {
                    "first_name": customer_data.get("first_name", ""),
                    "last_name": customer_data.get("last_name", ""),
                    "email": customer_data.get("email", ""),
                    "phone": customer_data.get("phone", ""),
                    "verified_email": customer_data.get("verified_email", True),
                    "accepts_marketing": customer_data.get("accepts_marketing", False),
                    "state": customer_data.get("state", "enabled"),
                    "note": customer_data.get("note", ""),
                    "tags": customer_data.get("tags", ""),
                    "addresses": customer_data.get("addresses", [])
                }
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{store_domain}/admin/api/2023-10/customers.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_customer,
                    timeout=30.0
                )
                
                if response.status_code == 201:
                    customer_result = response.json()["customer"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Customer created successfully",
                        data={
                            "shopify_customer_id": customer_result["id"],
                            "email": customer_result["email"],
                            "first_name": customer_result["first_name"],
                            "last_name": customer_result["last_name"],
                            "phone": customer_result.get("phone", ""),
                            "created_at": customer_result["created_at"],
                            "updated_at": customer_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to create customer: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to create Shopify customer", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to create customer: {str(e)}",
                errors=[str(e)]
            )
    
    async def update_shopify_customer(
        self,
        store_domain: str,
        access_token: str,
        customer_id: int,
        customer_data: Dict[str, Any]
    ) -> ShopifyResponse:
        """Update an existing customer in Shopify."""
        try:
            self.logger.info("Updating Shopify customer", customer_id=customer_id)
            
            # Prepare customer data for Shopify API
            shopify_customer = {
                "customer": {
                    "id": customer_id,
                    "first_name": customer_data.get("first_name"),
                    "last_name": customer_data.get("last_name"),
                    "email": customer_data.get("email"),
                    "phone": customer_data.get("phone"),
                    "verified_email": customer_data.get("verified_email"),
                    "accepts_marketing": customer_data.get("accepts_marketing"),
                    "state": customer_data.get("state"),
                    "note": customer_data.get("note"),
                    "tags": customer_data.get("tags")
                }
            }
            
            # Remove None values
            shopify_customer["customer"] = {
                k: v for k, v in shopify_customer["customer"].items() 
                if v is not None
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{store_domain}/admin/api/2023-10/customers/{customer_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json=shopify_customer,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    customer_result = response.json()["customer"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Customer updated successfully",
                        data={
                            "shopify_customer_id": customer_result["id"],
                            "email": customer_result["email"],
                            "first_name": customer_result["first_name"],
                            "last_name": customer_result["last_name"],
                            "phone": customer_result.get("phone", ""),
                            "updated_at": customer_result["updated_at"]
                        }
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to update customer: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to update Shopify customer", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to update customer: {str(e)}",
                errors=[str(e)]
            )
    
    async def get_shopify_customer(
        self,
        store_domain: str,
        access_token: str,
        customer_id: int
    ) -> ShopifyResponse:
        """Get a customer from Shopify."""
        try:
            self.logger.info("Getting Shopify customer", customer_id=customer_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/customers/{customer_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    customer_result = response.json()["customer"]
                    
                    return ShopifyResponse(
                        success=True,
                        message="Customer retrieved successfully",
                        data={
                            "shopify_customer_id": customer_result["id"],
                            "email": customer_result["email"],
                            "first_name": customer_result["first_name"],
                            "last_name": customer_result["last_name"],
                            "phone": customer_result.get("phone", ""),
                            "verified_email": customer_result.get("verified_email", False),
                            "accepts_marketing": customer_result.get("accepts_marketing", False),
                            "state": customer_result.get("state", "enabled"),
                            "note": customer_result.get("note", ""),
                            "tags": customer_result.get("tags", ""),
                            "total_spent": customer_result.get("total_spent", "0.00"),
                            "orders_count": customer_result.get("orders_count", 0),
                            "created_at": customer_result["created_at"],
                            "updated_at": customer_result["updated_at"],
                            "addresses": customer_result.get("addresses", [])
                        }
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Customer not found",
                        errors=["Customer not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to get customer: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to get Shopify customer", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to get customer: {str(e)}",
                errors=[str(e)]
            )
    
    async def delete_shopify_customer(
        self,
        store_domain: str,
        access_token: str,
        customer_id: int
    ) -> ShopifyResponse:
        """Delete a customer from Shopify."""
        try:
            self.logger.info("Deleting Shopify customer", customer_id=customer_id)
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"https://{store_domain}/admin/api/2023-10/customers/{customer_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return ShopifyResponse(
                        success=True,
                        message="Customer deleted successfully",
                        data={"shopify_customer_id": customer_id}
                    )
                elif response.status_code == 404:
                    return ShopifyResponse(
                        success=False,
                        message="Customer not found",
                        errors=["Customer not found"]
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyResponse(
                        success=False,
                        message=f"Failed to delete customer: {response.status_code}",
                        errors=[error_data.get("errors", [f"HTTP {response.status_code}"])]
                    )
                    
        except Exception as e:
            self.logger.error("Failed to delete Shopify customer", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to delete customer: {str(e)}",
                errors=[str(e)]
            )
    
    async def search_shopify_customers(
        self,
        store_domain: str,
        access_token: str,
        query: str,
        limit: int = 50
    ) -> ShopifyListResponse:
        """Search customers in Shopify."""
        try:
            self.logger.info("Searching Shopify customers", query=query)
            
            # Build query parameters
            params = {
                "limit": min(limit, 250),  # Shopify max limit is 250
                "query": query
            }
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/customers/search.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    customers = data.get("customers", [])
                    
                    # Process customers
                    processed_customers = []
                    for customer in customers:
                        processed_customers.append({
                            "shopify_customer_id": customer["id"],
                            "email": customer["email"],
                            "first_name": customer["first_name"],
                            "last_name": customer["last_name"],
                            "phone": customer.get("phone", ""),
                            "total_spent": customer.get("total_spent", "0.00"),
                            "orders_count": customer.get("orders_count", 0),
                            "state": customer.get("state", "enabled"),
                            "created_at": customer["created_at"],
                            "updated_at": customer["updated_at"]
                        })
                    
                    return ShopifyListResponse(
                        items=processed_customers,
                        total_count=len(processed_customers),
                        page=1,
                        page_size=params["limit"],
                        has_next=False  # Search doesn't support pagination
                    )
                else:
                    error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
                    return ShopifyListResponse(
                        items=[],
                        total_count=0,
                        page=1,
                        page_size=params["limit"],
                        has_next=False
                    )
                    
        except Exception as e:
            self.logger.error("Failed to search Shopify customers", error=str(e))
            return ShopifyListResponse(
                items=[],
                total_count=0,
                page=1,
                page_size=limit,
                has_next=False
            )
    
    async def list_shopify_customers(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 50,
        page: int = 1,
        state: Optional[str] = None,
        created_at_min: Optional[str] = None,
        created_at_max: Optional[str] = None
    ) -> ShopifyListResponse:
        """List customers from Shopify."""
        try:
            self.logger.info("Listing Shopify customers", limit=limit, page=page)
            
            # Build query parameters
            params = {
                "limit": min(limit, 250),  # Shopify max limit is 250
                "page": page
            }
            
            if state:
                params["state"] = state
            if created_at_min:
                params["created_at_min"] = created_at_min
            if created_at_max:
                params["created_at_max"] = created_at_max
            
            # Make API call to Shopify
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{store_domain}/admin/api/2023-10/customers.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    params=params,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    customers = data.get("customers", [])
                    
                    # Process customers
                    processed_customers = []
                    for customer in customers:
                        processed_customers.append({
                            "shopify_customer_id": customer["id"],
                            "email": customer["email"],
                            "first_name": customer["first_name"],
                            "last_name": customer["last_name"],
                            "phone": customer.get("phone", ""),
                            "total_spent": customer.get("total_spent", "0.00"),
                            "orders_count": customer.get("orders_count", 0),
                            "state": customer.get("state", "enabled"),
                            "created_at": customer["created_at"],
                            "updated_at": customer["updated_at"]
                        })
                    
                    # Check if there are more pages
                    has_next = len(customers) == params["limit"]
                    
                    return ShopifyListResponse(
                        items=processed_customers,
                        total_count=len(processed_customers),  # This would need pagination info from headers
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
            self.logger.error("Failed to list Shopify customers", error=str(e))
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
    async def sync_shopify_customers(
        self,
        store_domain: str,
        access_token: str,
        limit: int = 250,
        created_at_min: Optional[str] = None
    ) -> ShopifyResponse:
        """Sync customers from Shopify."""
        try:
            self.logger.info("Syncing Shopify customers", store_domain=store_domain)
            
            all_customers = []
            page = 1
            
            while True:
                # Get customers for current page
                list_response = await self.list_shopify_customers(
                    store_domain=store_domain,
                    access_token=access_token,
                    limit=limit,
                    page=page,
                    created_at_min=created_at_min
                )
                
                if not list_response.items:
                    break
                
                all_customers.extend(list_response.items)
                
                if not list_response.has_next:
                    break
                
                page += 1
                
                # Add delay to respect rate limits
                await asyncio.sleep(0.5)
            
            return ShopifyResponse(
                success=True,
                message=f"Synced {len(all_customers)} customers successfully",
                data={
                    "customers_synced": len(all_customers),
                    "customers": all_customers
                }
            )
            
        except Exception as e:
            self.logger.error("Failed to sync Shopify customers", error=str(e))
            return ShopifyResponse(
                success=False,
                message=f"Failed to sync customers: {str(e)}",
                errors=[str(e)]
            )
