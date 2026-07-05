import jwt as pyjwt
import pytest

from app.core import security


def test_password_hash_roundtrip():
    h = security.hash_password("s3cret!")
    assert security.verify_password("s3cret!", h)
    assert not security.verify_password("wrong", h)


def test_access_token_roundtrip():
    token, expires_in = security.create_access_token("user-1", "learner")
    assert expires_in == 15 * 60
    claims = security.decode_access_token(token)
    assert claims["sub"] == "user-1"
    assert claims["role"] == "learner"
    assert claims["jti"]


def test_forged_token_rejected():
    token, _ = security.create_access_token("user-1", "learner")
    header, payload, sig = token.split(".")
    with pytest.raises(pyjwt.PyJWTError):
        security.decode_access_token(f"{header}.{payload}.AAAA{sig[4:]}")


def test_expired_token_rejected(monkeypatch):
    from app.core.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "access_token_minutes", -1)
    token, _ = security.create_access_token("user-1", "learner")
    with pytest.raises(pyjwt.ExpiredSignatureError):
        security.decode_access_token(token)


def test_refresh_token_split_and_verify():
    plain, hashed, jti = security.new_refresh_token()
    parsed = security.split_refresh_token(plain)
    assert parsed is not None and parsed[0] == jti
    assert security.verify_refresh_token(plain, hashed)
    assert not security.verify_refresh_token(plain + "x", hashed)
    assert security.split_refresh_token("garbage") is None
