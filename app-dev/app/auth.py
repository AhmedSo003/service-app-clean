import json
import os
from functools import wraps

from flask import abort, request


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in (value or "").split(",") if item.strip()]


def _parse_groups(raw_groups: str) -> list[str]:
    raw_groups = (raw_groups or "").strip()
    if not raw_groups:
        return []

    if raw_groups.startswith("["):
        try:
            parsed = json.loads(raw_groups)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass

    return _split_csv(raw_groups)


def get_allowed_groups(env_name: str) -> list[str]:
    return _split_csv(os.getenv(env_name, ""))


def get_current_user() -> dict:
    email = request.headers.get("X-Pomerium-Claim-Email", "").strip()
    groups = _parse_groups(request.headers.get("X-Pomerium-Claim-Groups", ""))

    allow_local_fallback = os.getenv("ALLOW_LOCAL_AUTH_FALLBACK", "false").lower() == "true"
    if not email and allow_local_fallback:
        email = os.getenv("LOCAL_USER_EMAIL", "local-admin@ztna.lab").strip()
        groups = _parse_groups(os.getenv("LOCAL_USER_GROUPS", "admins"))

    return {
        "email": email,
        "groups": groups,
        "is_authenticated": bool(email),
    }


def has_group(user: dict, *allowed_groups: str) -> bool:
    return any(group in user.get("groups", []) for group in allowed_groups)


def require_groups(*allowed_groups: str):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user["is_authenticated"]:
                abort(401, description="Authentication headers are missing.")
            if allowed_groups and not has_group(user, *allowed_groups):
                abort(403, description="You do not have permission to access this resource.")
            return view_func(*args, **kwargs)

        return wrapper

    return decorator
