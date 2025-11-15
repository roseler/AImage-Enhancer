from fastapi import APIRouter, HTTPException
from ..config import settings

router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.get("/status")
async def billing_status():
    enabled = bool(settings.STRIPE_SECRET_KEY)
    return {"stripe_enabled": enabled}

# You can add endpoints like /create-checkout-session and /webhook later.