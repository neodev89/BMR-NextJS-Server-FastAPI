import hashlib
import hmac


async def verify_session_token(
    raw_token: str, 
    stored_token_hash: str
) -> bool:
    computed_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    return hmac.compare_digest(computed_hash, stored_token_hash)
