import hashlib
import secrets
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


def get_session_expiry(minutes: int = 1) -> int:
    expiry_dt = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return int(expiry_dt.timestamp() * 1000)
