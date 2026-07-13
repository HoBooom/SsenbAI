"""JWT(단기 access) + 회전 refresh 헬퍼. passlib 금지(3.13 crypt 제거) — bcrypt 직접 사용."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import bcrypt
import jwt

from app.core.config import get_settings

ALGORITHM = "HS256"


# ---- 비밀번호 ----

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode(), hashed.encode())
    except ValueError:
        return False


# ---- access JWT ----

def create_access_token(user_id: str, role: str) -> tuple[str, int]:
    """(token, expires_in_sec)"""
    settings = get_settings()
    expires_in = settings.access_token_minutes * 60
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "role": role,
        "jti": uuid4().hex,
        "iat": now,
        "exp": now + timedelta(seconds=expires_in),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM), expires_in


def decode_access_token(token: str) -> dict:
    """유효하지 않으면 jwt.PyJWTError 계열 예외를 던진다."""
    return jwt.decode(token, get_settings().secret_key, algorithms=[ALGORITHM])


# ---- refresh (불투명 토큰, SHA-256 해시 저장) ----
# 고엔트로피 랜덤 토큰이라 bcrypt(느린 해시·72바이트 제한)가 아닌 SHA-256이 적합하다.

def _sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def new_refresh_token() -> tuple[str, str, str]:
    """(평문 토큰, sha256 해시, jti). 평문 형식: '{jti}.{secret}' — jti로 세션 조회 후 해시 대조."""
    jti = uuid4().hex
    secret = secrets.token_urlsafe(48)
    plain = f"{jti}.{secret}"
    return plain, _sha256(plain), jti


def split_refresh_token(plain: str) -> tuple[str, str] | None:
    """평문 refresh에서 (jti, secret)을 분리. 형식 불일치 시 None."""
    parts = plain.split(".", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None
    return parts[0], parts[1]


def verify_refresh_token(plain: str, hashed: str) -> bool:
    return secrets.compare_digest(_sha256(plain), hashed)


def refresh_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(days=get_settings().refresh_token_days)


# ---- 진단 익명 토큰 (F-DIAG-001, api-spec §8.1 — refresh 토큰 선례) ----
# 고엔트로피 불투명 토큰, 서버는 SHA-256 해시만 저장. 재조회 불가(프론트 localStorage 보관).

def new_diagnostic_token() -> tuple[str, str]:
    """(평문 'dg_…', sha256 해시). 비로그인 진단 세션 시작 시 1회 발급."""
    plain = "dg_" + secrets.token_urlsafe(32)
    return plain, _sha256(plain)


def verify_diagnostic_token(plain: str, hashed: str) -> bool:
    return secrets.compare_digest(_sha256(plain), hashed)
