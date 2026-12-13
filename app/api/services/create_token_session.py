import hashlib
import secrets
import time
from datetime import datetime, timedelta, timezone


async def create_token_session_user() -> tuple[str, str] | None:
    """
    Restituisce (raw_token, token_hash):
    - raw_token va nel cookie HttpOnly dell'utente
    - token_hash va salvato nel database
    """
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    if not raw_token and not token_hash:
        return None

    return raw_token, token_hash



def get_expires_at_ms(ttl_ms: int = 1) -> int:
    now_ms = int(time.time() * 1000)
    return now_ms + ttl_ms
