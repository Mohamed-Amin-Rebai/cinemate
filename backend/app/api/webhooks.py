import base64
import hashlib
import hmac
import json
import logging
import os

from fastapi import APIRouter, Request, HTTPException, status
from prisma.models import User

from app.db.user_repo import get_or_create_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/webhooks",
    tags=["Webhooks"],
)

CLERK_WEBHOOK_SECRET = os.environ.get("CLERK_WEBHOOK_SECRET", "")


def _verify_svix_signature(
    payload: bytes,
    svix_id: str,
    svix_timestamp: str,
    svix_signature: str,
) -> bool:
    """
    Verify a Clerk webhook using Svix's HMAC-SHA256 scheme.

    Signed content is:  svix_id.svix_timestamp.raw_body
    Key is base64-decoded after stripping the `whsec_` prefix.
    """
    if not CLERK_WEBHOOK_SECRET:
        logger.error("CLERK_WEBHOOK_SECRET is not set")
        return False

    secret = CLERK_WEBHOOK_SECRET
    if secret.startswith("whsec_"):
        secret = secret[6:]

    try:
        raw_secret = base64.b64decode(secret)
    except Exception:
        logger.error("Invalid CLERK_WEBHOOK_SECRET format")
        return False

    to_sign = f"{svix_id}.{svix_timestamp}.".encode("utf-8") + payload
    expected = base64.b64encode(
        hmac.new(raw_secret, to_sign, hashlib.sha256).digest()
    ).decode("utf-8")

    # Header can contain multiple space-separated signatures: "v1,abc v1,def"
    for item in svix_signature.split(" "):
        parts = item.split(",", 1)
        if len(parts) != 2:
            continue
        version, value = parts
        if version != "v1":
            continue
        if hmac.compare_digest(value, expected):
            return True

    return False


@router.post("/clerk")
async def clerk_webhook(request: Request):
    """
    Receive Clerk webhooks. Currently handles `user.created` (upsert by clerkId).
    Responds 200 quickly; Clerk retries non-2xx responses for up to 3 days.
    """
    # Read raw body — must happen before any JSON parsing
    payload = await request.body()

    svix_id = request.headers.get("svix-id", "")
    svix_timestamp = request.headers.get("svix-timestamp", "")
    svix_signature = request.headers.get("svix-signature", "")

    if not (svix_id and svix_timestamp and svix_signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing Svix headers",
        )

    if not _verify_svix_signature(
        payload, svix_id, svix_timestamp, svix_signature
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )

    try:
        event = json.loads(payload)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload",
        )

    event_type = event.get("type")
    data = event.get("data", {})

    if event_type == "user.created":
        clerk_id = data.get("id")
        if not clerk_id:
            logger.warning("user.created event missing data.id")
            return {"received": True}

        # Extract primary email from Clerk's payload shape
        email = None
        email_addresses = data.get("email_addresses", [])
        primary_id = data.get("primary_email_address_id")

        for addr in email_addresses:
            if addr.get("id") == primary_id:
                email = addr.get("email_address")
                break

        # Fallback: just use the first email if primary lookup failed
        if not email and email_addresses:
            email = email_addresses[0].get("email_address")

        username = data.get("username")

        await get_or_create_user(
            clerk_id=clerk_id,
            email=email,
            username=username,
        )

        logger.info(f"Provisioned user {clerk_id} via webhook")

    elif event_type in ("user.updated",):
        # Optional: keep email/username in sync on updates
        clerk_id = data.get("id")
        if clerk_id:
            email = None
            email_addresses = data.get("email_addresses", [])
            primary_id = data.get("primary_email_address_id")
            for addr in email_addresses:
                if addr.get("id") == primary_id:
                    email = addr.get("email_address")
                    break
            if not email and email_addresses:
                email = email_addresses[0].get("email_address")
            username = data.get("username")
            await get_or_create_user(
                clerk_id=clerk_id,
                email=email,
                username=username,
            )

    # Return 200 so Clerk doesn't retry
    return {"received": True}