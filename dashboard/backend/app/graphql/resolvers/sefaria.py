# dashboard/backend/app/graphql/resolvers/sefaria.py
"""Resolvers for Sefaria text queries."""

from typing import Optional
import httpx

from app.graphql.types.sefaria import SefariaText, SefariaLink

SEFARIA_API = "https://www.sefaria.org/api/v3"


def get_sefaria_text(reference: str) -> Optional[SefariaText]:
    """
    Fetch text from Sefaria API.

    Args:
        reference: Text reference (e.g., "Genesis 1:1", "Berakhot 2a")

    Returns:
        SefariaText if successful, None if API unavailable or error
    """
    try:
        # Use httpx for sync HTTP requests
        with httpx.Client() as client:
            resp = client.get(
                f"{SEFARIA_API}/texts/{reference}",
                params={"version": "all"}
            )
            if resp.status_code != 200:
                return None

            data = resp.json()

            # Extract Hebrew and English text
            hebrew = ""
            english = None
            if "versions" in data:
                for v in data["versions"]:
                    if v.get("language") == "he":
                        text = v.get("text", [])
                        hebrew = " ".join(text) if isinstance(text, list) else str(text)
                    elif v.get("language") == "en":
                        text = v.get("text", [])
                        english = " ".join(text) if isinstance(text, list) else str(text)

            return SefariaText(
                reference=reference,
                hebrew=hebrew,
                english=english,
                links=[]
            )
    except Exception:
        return None
