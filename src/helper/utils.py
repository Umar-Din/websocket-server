from typing import List, Optional


def origin_allowed(origin: Optional[str],allowed_origins:List[str]) -> bool:
    if not origin:
        return False
    return origin in allowed_origins or "*" in allowed_origins 


def authorize_channel(user_sub: str, user_roles: list, channel: str) -> bool:
    # Example rules:
    # - public channels: "orders" -> allow everyone
    # - private user channel: "private:user:{user_id}" -> only that user or admin
    if channel == "broadcast":
        return True
    if channel.startswith("private:user:"):
        try:
            uid = channel.split(":")[-1]
        except Exception:
            return False
        return (uid == user_sub) or ("admin" in user_roles)
    # default deny
    return False