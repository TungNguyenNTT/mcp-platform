"""
Webhook Management Service

This module contains webhook management logic for integration platforms,
including webhook creation, validation, and event processing.
"""

import asyncio
import hashlib
import hmac
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from uuid import UUID, uuid4

import aiohttp
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .models import (
    IntegrationWebhook,
    IntegrationPlatform,
    WebhookManagementRequest,
    IntegrationResponse,
    WebhookResponse,
)

logger = structlog.get_logger(__name__)


class WebhookManagementService:
    """Webhook management service for integration platforms."""
    
    def __init__(self, db_manager=None):
        """Initialize webhook management service."""
        self.db_manager = db_manager
        self.logger = logger.bind(service="webhook_management")
        self.webhook_processors = {
            "ecommerce_platform": self._process_ecommerce_webhook,
            "payment_processor": self._process_payment_webhook,
            "shipping_provider": self._process_shipping_webhook,
            "third_party_service": self._process_third_party_webhook,
        }
    
    async def create_webhook(self, request: WebhookManagementRequest) -> IntegrationResponse:
        """
        Create a new webhook for an integration platform.
        
        Args:
            request: Webhook management request
            
        Returns:
            Integration response with webhook details
        """
        try:
            self.logger.info("Creating webhook", platform_id=str(request.platform_id))
            
            # Get platform information
            if self.db_manager:
                platform = await self.db_manager.integration_data_access.get_integration_platform(request.platform_id)
                if not platform:
                    return IntegrationResponse(
                        success=False,
                        message="Platform not found",
                        errors=["Platform not found"]
                    )
            else:
                # Mock platform for testing
                platform = IntegrationPlatform(
                    id=request.platform_id,
                    platform_name="Mock Platform",
                    platform_type="ecommerce_platform",
                    integration_config={},
                    credentials={}
                )
            
            # Create webhook
            webhook = IntegrationWebhook(
                id=uuid4(),
                webhook_name=request.webhook_name,
                platform_id=request.platform_id,
                webhook_url=request.webhook_url,
                webhook_secret=request.webhook_secret,
                webhook_events=request.webhook_events,
                is_active=request.is_active,
                webhook_data={
                    "platform_name": platform.platform_name,
                    "platform_type": platform.platform_type,
                    "created_by": "system",
                }
            )
            
            # Store webhook
            if self.db_manager:
                await self.db_manager.integration_data_access.create_integration_webhook(webhook)
            
            # Register webhook with platform (mock)
            await self._register_webhook_with_platform(webhook, platform)
            
            self.logger.info("Webhook created successfully", webhook_id=str(webhook.id))
            return IntegrationResponse(
                success=True,
                message="Webhook created successfully",
                data=webhook.model_dump()
            )
            
        except Exception as e:
            self.logger.error("Failed to create webhook", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to create webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def _register_webhook_with_platform(self, webhook: IntegrationWebhook, platform: IntegrationPlatform):
        """Register webhook with the integration platform."""
        try:
            # Mock webhook registration
            # In production, this would make API calls to register the webhook
            self.logger.info("Registering webhook with platform", 
                           webhook_id=str(webhook.id), 
                           platform_name=platform.platform_name)
            
            # Simulate API call delay
            await asyncio.sleep(0.1)
            
            self.logger.info("Webhook registered successfully", webhook_id=str(webhook.id))
            
        except Exception as e:
            self.logger.error("Failed to register webhook with platform", error=str(e))
            raise
    
    async def process_webhook_event(self, webhook_id: UUID, event_data: Dict[str, Any], 
                                  headers: Dict[str, str]) -> IntegrationResponse:
        """
        Process incoming webhook event.
        
        Args:
            webhook_id: ID of the webhook
            event_data: Webhook event data
            headers: HTTP headers from webhook request
            
        Returns:
            Processing response
        """
        try:
            self.logger.info("Processing webhook event", webhook_id=str(webhook_id))
            
            # Get webhook information
            if self.db_manager:
                webhook = await self.db_manager.integration_data_access.get_integration_webhook(webhook_id)
                if not webhook:
                    return IntegrationResponse(
                        success=False,
                        message="Webhook not found",
                        errors=["Webhook not found"]
                    )
            else:
                # Mock webhook for testing
                webhook = IntegrationWebhook(
                    id=webhook_id,
                    webhook_name="Mock Webhook",
                    platform_id=uuid4(),
                    webhook_url="https://example.com/webhook",
                    webhook_events=["test_event"],
                    is_active=True
                )
            
            # Validate webhook signature
            if not await self._validate_webhook_signature(webhook, event_data, headers):
                return IntegrationResponse(
                    success=False,
                    message="Invalid webhook signature",
                    errors=["Webhook signature validation failed"]
                )
            
            # Get platform information
            if self.db_manager:
                platform = await self.db_manager.integration_data_access.get_integration_platform(webhook.platform_id)
            else:
                platform = IntegrationPlatform(
                    id=webhook.platform_id,
                    platform_name="Mock Platform",
                    platform_type="ecommerce_platform",
                    integration_config={},
                    credentials={}
                )
            
            # Process webhook based on platform type
            processor = self.webhook_processors.get(platform.platform_type)
            if not processor:
                return IntegrationResponse(
                    success=False,
                    message="Unsupported platform type",
                    errors=[f"Unsupported platform type: {platform.platform_type}"]
                )
            
            result = await processor(webhook, platform, event_data, headers)
            
            # Update webhook last triggered
            webhook.last_triggered = datetime.now(timezone.utc)
            if self.db_manager:
                await self.db_manager.integration_data_access.update_integration_webhook(webhook)
            
            self.logger.info("Webhook event processed successfully", webhook_id=str(webhook_id))
            return IntegrationResponse(
                success=True,
                message="Webhook event processed successfully",
                data=result
            )
            
        except Exception as e:
            self.logger.error("Failed to process webhook event", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to process webhook event: {str(e)}",
                errors=[str(e)]
            )
    
    async def _validate_webhook_signature(self, webhook: IntegrationWebhook, event_data: Dict[str, Any], 
                                        headers: Dict[str, str]) -> bool:
        """Validate webhook signature."""
        try:
            if not webhook.webhook_secret:
                # No secret configured, skip validation
                return True
            
            # Get signature from headers
            signature = headers.get("X-Webhook-Signature") or headers.get("X-Hub-Signature-256")
            if not signature:
                self.logger.warning("No webhook signature found in headers")
                return False
            
            # Calculate expected signature
            payload = json.dumps(event_data, sort_keys=True)
            expected_signature = hmac.new(
                webhook.webhook_secret.encode(),
                payload.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Compare signatures
            if signature.startswith("sha256="):
                signature = signature[7:]
            
            is_valid = hmac.compare_digest(signature, expected_signature)
            
            if not is_valid:
                self.logger.warning("Webhook signature validation failed")
            
            return is_valid
            
        except Exception as e:
            self.logger.error("Webhook signature validation error", error=str(e))
            return False
    
    async def _process_ecommerce_webhook(self, webhook: IntegrationWebhook, platform: IntegrationPlatform, 
                                       event_data: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Process e-commerce platform webhook."""
        try:
            self.logger.info("Processing e-commerce webhook", webhook_id=str(webhook.id))
            
            # Extract event type
            event_type = event_data.get("event_type") or headers.get("X-Event-Type")
            
            # Process based on event type
            if event_type == "order.created":
                return await self._process_order_created(event_data)
            elif event_type == "order.updated":
                return await self._process_order_updated(event_data)
            elif event_type == "product.created":
                return await self._process_product_created(event_data)
            elif event_type == "product.updated":
                return await self._process_product_updated(event_data)
            else:
                return await self._process_generic_ecommerce_event(event_data, event_type)
                
        except Exception as e:
            self.logger.error("E-commerce webhook processing failed", error=str(e))
            return {"error": str(e)}
    
    async def _process_payment_webhook(self, webhook: IntegrationWebhook, platform: IntegrationPlatform, 
                                     event_data: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Process payment processor webhook."""
        try:
            self.logger.info("Processing payment webhook", webhook_id=str(webhook.id))
            
            # Extract event type
            event_type = event_data.get("type") or event_data.get("event_type")
            
            # Process based on event type
            if event_type == "payment_intent.succeeded":
                return await self._process_payment_succeeded(event_data)
            elif event_type == "payment_intent.payment_failed":
                return await self._process_payment_failed(event_data)
            elif event_type == "charge.dispute.created":
                return await self._process_dispute_created(event_data)
            else:
                return await self._process_generic_payment_event(event_data, event_type)
                
        except Exception as e:
            self.logger.error("Payment webhook processing failed", error=str(e))
            return {"error": str(e)}
    
    async def _process_shipping_webhook(self, webhook: IntegrationWebhook, platform: IntegrationPlatform, 
                                      event_data: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Process shipping provider webhook."""
        try:
            self.logger.info("Processing shipping webhook", webhook_id=str(webhook.id))
            
            # Extract event type
            event_type = event_data.get("event_type") or event_data.get("type")
            
            # Process based on event type
            if event_type == "shipment.created":
                return await self._process_shipment_created(event_data)
            elif event_type == "shipment.updated":
                return await self._process_shipment_updated(event_data)
            elif event_type == "tracking.updated":
                return await self._process_tracking_updated(event_data)
            else:
                return await self._process_generic_shipping_event(event_data, event_type)
                
        except Exception as e:
            self.logger.error("Shipping webhook processing failed", error=str(e))
            return {"error": str(e)}
    
    async def _process_third_party_webhook(self, webhook: IntegrationWebhook, platform: IntegrationPlatform, 
                                         event_data: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
        """Process third-party service webhook."""
        try:
            self.logger.info("Processing third-party webhook", webhook_id=str(webhook.id))
            
            # Generic processing for third-party services
            return {
                "processed": True,
                "event_data": event_data,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "webhook_id": str(webhook.id)
            }
            
        except Exception as e:
            self.logger.error("Third-party webhook processing failed", error=str(e))
            return {"error": str(e)}
    
    # Event-specific processors
    async def _process_order_created(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process order created event."""
        return {
            "event_type": "order.created",
            "order_id": event_data.get("id"),
            "customer_id": event_data.get("customer", {}).get("id"),
            "total_amount": event_data.get("total_price"),
            "currency": event_data.get("currency"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_order_updated(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process order updated event."""
        return {
            "event_type": "order.updated",
            "order_id": event_data.get("id"),
            "status": event_data.get("fulfillment_status"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_product_created(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process product created event."""
        return {
            "event_type": "product.created",
            "product_id": event_data.get("id"),
            "title": event_data.get("title"),
            "price": event_data.get("price"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_product_updated(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process product updated event."""
        return {
            "event_type": "product.updated",
            "product_id": event_data.get("id"),
            "title": event_data.get("title"),
            "price": event_data.get("price"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_payment_succeeded(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment succeeded event."""
        return {
            "event_type": "payment.succeeded",
            "payment_id": event_data.get("id"),
            "amount": event_data.get("amount"),
            "currency": event_data.get("currency"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_payment_failed(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment failed event."""
        return {
            "event_type": "payment.failed",
            "payment_id": event_data.get("id"),
            "failure_code": event_data.get("failure_code"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_shipment_created(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process shipment created event."""
        return {
            "event_type": "shipment.created",
            "shipment_id": event_data.get("id"),
            "tracking_number": event_data.get("tracking_number"),
            "carrier": event_data.get("carrier"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_tracking_updated(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process tracking updated event."""
        return {
            "event_type": "tracking.updated",
            "tracking_number": event_data.get("tracking_number"),
            "status": event_data.get("status"),
            "location": event_data.get("location"),
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_generic_ecommerce_event(self, event_data: Dict[str, Any], event_type: str) -> Dict[str, Any]:
        """Process generic e-commerce event."""
        return {
            "event_type": event_type,
            "data": event_data,
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_generic_payment_event(self, event_data: Dict[str, Any], event_type: str) -> Dict[str, Any]:
        """Process generic payment event."""
        return {
            "event_type": event_type,
            "data": event_data,
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def _process_generic_shipping_event(self, event_data: Dict[str, Any], event_type: str) -> Dict[str, Any]:
        """Process generic shipping event."""
        return {
            "event_type": event_type,
            "data": event_data,
            "processed_at": datetime.now(timezone.utc).isoformat()
        }
    
    async def list_webhooks(self, platform_id: Optional[UUID] = None) -> List[WebhookResponse]:
        """List webhooks with optional platform filter."""
        try:
            # Mock webhook list
            webhooks = []
            
            # In production, would query database
            if platform_id:
                webhooks.append(WebhookResponse(
                    webhook_id=uuid4(),
                    webhook_name="Order Webhook",
                    status="active",
                    last_triggered=datetime.now(timezone.utc),
                    trigger_count=150,
                    success_rate=95.5
                ))
            else:
                webhooks.extend([
                    WebhookResponse(
                        webhook_id=uuid4(),
                        webhook_name="Order Webhook",
                        status="active",
                        last_triggered=datetime.now(timezone.utc),
                        trigger_count=150,
                        success_rate=95.5
                    ),
                    WebhookResponse(
                        webhook_id=uuid4(),
                        webhook_name="Payment Webhook",
                        status="active",
                        last_triggered=datetime.now(timezone.utc),
                        trigger_count=200,
                        success_rate=98.0
                    )
                ])
            
            self.logger.info("Listed webhooks", count=len(webhooks))
            return webhooks
            
        except Exception as e:
            self.logger.error("Failed to list webhooks", error=str(e))
            return []
    
    async def update_webhook(self, webhook_id: UUID, updates: Dict[str, Any]) -> IntegrationResponse:
        """Update webhook configuration."""
        try:
            self.logger.info("Updating webhook", webhook_id=str(webhook_id))
            
            # Mock webhook update
            # In production, would update database and platform
            
            self.logger.info("Webhook updated successfully", webhook_id=str(webhook_id))
            return IntegrationResponse(
                success=True,
                message="Webhook updated successfully",
                data={"webhook_id": str(webhook_id), "updates": updates}
            )
            
        except Exception as e:
            self.logger.error("Failed to update webhook", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to update webhook: {str(e)}",
                errors=[str(e)]
            )
    
    async def delete_webhook(self, webhook_id: UUID) -> IntegrationResponse:
        """Delete webhook."""
        try:
            self.logger.info("Deleting webhook", webhook_id=str(webhook_id))
            
            # Mock webhook deletion
            # In production, would delete from database and unregister from platform
            
            self.logger.info("Webhook deleted successfully", webhook_id=str(webhook_id))
            return IntegrationResponse(
                success=True,
                message="Webhook deleted successfully",
                data={"webhook_id": str(webhook_id)}
            )
            
        except Exception as e:
            self.logger.error("Failed to delete webhook", error=str(e))
            return IntegrationResponse(
                success=False,
                message=f"Failed to delete webhook: {str(e)}",
                errors=[str(e)]
            )
