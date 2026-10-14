import datetime as dt
import hashlib
import secrets

import bcrypt

MAX_PASSWORD_BYTES = 72
RESET_TOKEN_TTL_SECONDS = 900  # 15 minutes


def hash_password(password: str) -> str:
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError(f"Password exceeds bcrypt's {MAX_PASSWORD_BYTES}-byte limit")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        return False


def normalize_security_answer(answer: str) -> str:
    return answer.strip().lower()


def hash_security_answer(answer: str) -> str:
    normalized = normalize_security_answer(answer)
    return hash_password(normalized)


def verify_security_answer(answer: str, answer_hash: str) -> bool:
    normalized = normalize_security_answer(answer)
    return verify_password(normalized, answer_hash)


def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_reset_token(email: str, secret: str = "legalguard_reset_token_secret") -> str:
    timestamp = int(dt.datetime.now(dt.UTC).timestamp())
    sig = hashlib.sha256(f"{email.lower()}:{timestamp}:{secret}".encode()).hexdigest()
    return f"{timestamp}.{sig}"


def verify_reset_token(
    email: str,
    token: str,
    secret: str = "legalguard_reset_token_secret",
    max_age_seconds: int = RESET_TOKEN_TTL_SECONDS,
) -> bool:
    try:
        parts = token.split(".", 1)
        if len(parts) != 2:
            return False
        timestamp = int(parts[0])
        now = int(dt.datetime.now(dt.UTC).timestamp())
        if now - timestamp > max_age_seconds or timestamp > now + 60:
            return False
        expected_sig = hashlib.sha256(f"{email.lower()}:{timestamp}:{secret}".encode()).hexdigest()
        return secrets.compare_digest(parts[1], expected_sig)
    except Exception:
        return False
