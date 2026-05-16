import hashlib
import hmac
import json

import requests
from django.conf import settings


PAYSTACK_BASE_URL = "https://api.paystack.co"


def _headers():
    return {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }


def initialize_transaction(email, amount_kobo, reference, callback_url, metadata=None):
    """Initialize a Paystack transaction. Amount is in kobo (NGN * 100)."""
    payload = {
        "email": email,
        "amount": int(amount_kobo),
        "reference": reference,
        "callback_url": callback_url,
        "currency": "NGN",
    }
    if metadata:
        payload["metadata"] = metadata

    resp = requests.post(f"{PAYSTACK_BASE_URL}/transaction/initialize", json=payload, headers=_headers())
    data = resp.json()
    if data.get("status"):
        return data["data"]  # contains authorization_url, reference, access_code
    return None


def verify_transaction(reference):
    """Verify a Paystack transaction by reference."""
    resp = requests.get(f"{PAYSTACK_BASE_URL}/transaction/verify/{reference}", headers=_headers())
    data = resp.json()
    if data.get("status") and data["data"]["status"] == "success":
        return data["data"]
    return None


def verify_webhook_signature(body, signature):
    """Verify Paystack webhook signature."""
    expected = hmac.new(
        settings.PAYSTACK_WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha512,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
