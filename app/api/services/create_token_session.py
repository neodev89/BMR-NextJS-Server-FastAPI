import hashlib
import secrets
from datetime import datetime, timedelta, timezone

async def create_token_session_user() -> tuple[str, str]:
    """
    Restituisce (raw_token, token_hash):
    - raw_token va nel cookie HttpOnly dell'utente
    - token_hash va salvato nel database
    """
    raw_token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode('utf-8')).hexdigest()
    return raw_token, token_hash

def get_session_expiry(days: int = 7) -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=days)