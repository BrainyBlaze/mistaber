"""Google reCAPTCHA v2 verification."""

import os

import httpx


async def verify_recaptcha(token: str) -> bool:
    """Verify reCAPTCHA token with Google. Skip if secret key not configured."""
    secret = os.environ.get("RECAPTCHA_SECRET_KEY")
    if not secret:
        return True  # Local dev: skip verification
    if not token:
        return False
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://www.google.com/recaptcha/api/siteverify",
                data={"secret": secret, "response": token},
            )
            result = resp.json()
            return bool(result.get("success", False))
    except Exception:
        return False
