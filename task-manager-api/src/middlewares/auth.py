"""Autenticação JWT (HS256) com biblioteca padrão.

Token assinado com segredo vindo do ambiente (JWT_SECRET, ou SECRET_KEY
como fallback de desenvolvimento). Sem segredo configurado em produção,
a emissão/verificação falha em vez de aceitar token forjado.
"""
import base64
import hashlib
import hmac
import json
import time
from functools import wraps

from flask import g, jsonify, request

from src.config import settings

TOKEN_TTL_SECONDS = 3600


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))


def _secret() -> bytes:
    secret = getattr(settings, "JWT_SECRET", "") or settings.SECRET_KEY
    return secret.encode()


def issue_token(user_id, role):
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"sub": str(user_id), "role": role, "iat": now,
               "exp": now + TOKEN_TTL_SECONDS}
    signing_input = ".".join([
        _b64url(json.dumps(header, separators=(",", ":")).encode()),
        _b64url(json.dumps(payload, separators=(",", ":")).encode()),
    ])
    signature = hmac.new(_secret(), signing_input.encode(), hashlib.sha256).digest()
    return f"{signing_input}.{_b64url(signature)}"


def verify_token(token):
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(_b64url_decode(header_b64))
        if header.get("alg") != "HS256":
            return None
        signing_input = f"{header_b64}.{payload_b64}"
        expected = hmac.new(_secret(), signing_input.encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _b64url_decode(signature_b64)):
            return None
        payload = json.loads(_b64url_decode(payload_b64))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def _claims_from_request():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return verify_token(header[len("Bearer "):].strip())


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        claims = _claims_from_request()
        if not claims:
            return jsonify({"error": "Autenticação necessária"}), 401
        g.current_user = claims
        return view(*args, **kwargs)
    return wrapper


def require_role(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            claims = _claims_from_request()
            if not claims:
                return jsonify({"error": "Autenticação necessária"}), 401
            if claims.get("role") not in roles:
                return jsonify({"error": "Acesso negado"}), 403
            g.current_user = claims
            return view(*args, **kwargs)
        return wrapper
    return decorator
