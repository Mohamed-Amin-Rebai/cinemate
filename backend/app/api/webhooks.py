import json
import logging
from typing import Any

from fastapi import APIRouter, Request, HTTPException, status
from svix.webhooks import Webhook, WebhookVerificationError

from app.config import get_settings
from app.db.user_repo import delete_user_by_clerk_id, get_or_create_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/webhooks",
    tags=["Webhooks"],
)


def _extract_primary_email(data: dict[str, Any]) -> str | None:
    """Extract the primary email address from a Clerk user webhook payload."""
    email_addresses = data.get("email_addresses") or []
    primary_id = data.get("primary_email_address_id")

    for addr in email_addresses:
        if addr.get("id") == primary_id:
            return addr.get("email_address")

    if email_addresses:
        return email_addresses[0].get("email_address")

    return None


@router.post("/clerk")
async def clerk_webhook(request: Request):
    """
    Receive Clerk webhooks. Currently handles `user.created` and `user.updated` (upsert by clerkId).
    Responds 200 quickly; Clerk retries non-2xx responses for up to 3 days.
    """
    webhook_secret = get_settings().clerk_webhook_secret
    if not webhook_secret:
        logger.error("CLERK_WEBHOOK_SECRET is not configured")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook secret not configured",
        )

    # Read raw body before JSON parsing
    payload = await request.body()
    headers = dict(request.headers)

    try:
        payload_str = payload.decode("utf-8")
        wh = Webhook(webhook_secret)
        verified = wh.verify(payload_str, headers)
        event = verified if isinstance(verified, dict) else json.loads(payload_str)
    except WebhookVerificationError as e:
        logger.warning(f"Invalid webhook signature: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )
    except Exception as e:
        logger.warning(f"Error parsing webhook: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed webhook request",
        )

    event_type = event.get("type")
    data = event.get("data", {})

    if event_type in ("user.created", "user.updated"):
        clerk_id = data.get("id")
        if not clerk_id:
            logger.warning(f"{event_type} event missing data.id")
            return {"received": True}

        email = _extract_primary_email(data)
        username = data.get("username")

        await get_or_create_user(
            clerk_id=clerk_id,
            email=email,
            username=username,
        )

        logger.info(f"Synced user {clerk_id} via {event_type} webhook")

    elif event_type == "user.deleted":
        clerk_id = data.get("id")
        if not clerk_id:
            logger.warning("user.deleted event missing data.id")
            return {"received": True}

        deleted = await delete_user_by_clerk_id(clerk_id)
        if deleted:
            logger.info(f"Deleted user {clerk_id} and associated data via webhook")
        else:
            logger.info(f"user.deleted webhook for unknown clerk_id {clerk_id}")

    # Return 200 so Clerk doesn't retry
    return {"received": True}