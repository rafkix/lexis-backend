<<<<<<< HEAD
# app/modules/auth/dependencies.py
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.database import get_db
from app.modules.auth.models import User, UserStatus


# ---------------------------------------------------------------------------
# Token extraction
# ---------------------------------------------------------------------------
=======
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from jose import jwt, JWTError
from uuid import UUID

from app.core.config import settings
from app.core.database import get_db
from app.modules.auth.models import User


# =====================================================
# 🔍 TOKEN EXTRACTOR
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


def _extract_token(request: Request) -> str:
    """
<<<<<<< HEAD
    Authorization: Bearer <token> dan oladi,
    falls back to the access_token cookie if the header is absent.
    """
    auth_header = request.headers.get("Authorization")
    if auth_header:
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Authorization header must be: Bearer <token>",
            )
        return parts[1]

    cookie = request.cookies.get("access_token")
    if cookie:
        return cookie

    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required.")


# ---------------------------------------------------------------------------
# Core dependency
# ---------------------------------------------------------------------------
=======
    Tokenni header yoki cookie dan oladi.
    1. Authorization: Bearer <token>
    2. Cookie: access_token=<token>
    """
    # 1. Header dan tekshirish
    auth = request.headers.get("Authorization")
    if auth:
        parts = auth.split()
        if len(parts) != 2:
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED,
                "Authorization header is in the wrong format",
            )
        scheme, token = parts
        if scheme.lower() != "bearer":
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Carrier scheme required")
        return token

    # 2. Cookie dan tekshirish
    token = request.cookies.get("access_token")
    if token:
        return token

    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required")


# =====================================================
# 👤 CURRENT USER
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    token = _extract_token(request)

    try:
        payload = jwt.decode(
<<<<<<< HEAD
            token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM]
        )

        user_id: str = payload.get("sub")
        if not user_id or not isinstance(user_id, str):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token payload.")

        if payload.get("type") != "access":
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Access token required.")
=======
            token,
            settings.JWT_SECRET,
            algorithms=[settings.ALGORITHM],
        )
        user_id: str = payload.get("sub")

        if not user_id or not isinstance(user_id, str):
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED, "Token payload is incorrect"
            )

        token_type = payload.get("type")
        if token_type != "access":
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Access token required")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

        user_uuid = UUID(user_id)

    except (JWTError, ValueError):
<<<<<<< HEAD
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Token is invalid or has expired."
        )
=======
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token invalid or expired")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    result = await db.execute(
        select(User).options(selectinload(User.roles)).where(User.id == user_uuid)
    )
    user = result.scalar_one_or_none()

    if not user:
<<<<<<< HEAD
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found.")

    # compare against the enum member, not the raw string ".value"
    if not user.is_active or user.status == UserStatus.BLOCKED:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Account is inactive or blocked."
        )
=======
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    return user


<<<<<<< HEAD
# ---------------------------------------------------------------------------
# Optional user  (no 401 raised)
# ---------------------------------------------------------------------------


async def get_optional_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User | None:
    try:
        return await get_current_user(request, db)
    except HTTPException:
        return None


# ---------------------------------------------------------------------------
# Email-verified guard
# ---------------------------------------------------------------------------


async def get_verified_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Email address not verified.")
    return user


# ---------------------------------------------------------------------------
# Role guard
# ---------------------------------------------------------------------------


def require_roles(*role_names: str):
    """
    Example:
        Depends(require_roles("ADMIN"))
        Depends(require_roles("ADMIN", "MODERATOR"))  # either role is sufficient
    """
    upper = {r.upper() for r in role_names}

    async def _checker(user: User = Depends(get_current_user)) -> User:
        user_roles = {r.name.upper() for r in (user.roles or [])}
        if not user_roles & upper:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"Access denied. Required role(s): {', '.join(role_names)}",
            )
        return user

    return _checker


# ---------------------------------------------------------------------------
# Permission guard
# ---------------------------------------------------------------------------
=======
# =====================================================
# 🔓 ACTIVE USER
# =====================================================


async def get_active_user(
    user: User = Depends(get_current_user),
) -> User:
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User inactive")
    if user.status == "blocked":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User blocked")
    return user


# =====================================================
# ✅ VERIFIED USER
# =====================================================


async def get_verified_user(
    user: User = Depends(get_active_user),
) -> User:
    if not user.is_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Email not approved")
    return user


def require_roles(*role_names: str):
    for r in role_names:
        if not isinstance(r, str):
            raise ValueError(f"Invalid role: {r}.")

    async def checker(user: User = Depends(get_active_user)) -> User:
        user_roles = {role.name.upper() for role in (user.roles or [])}

        if not user_roles.intersection(r.upper() for r in role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(role_names)}",
            )

        return user

    return checker


# =====================================================
# 🔑 PERMISSION CHECK
# =====================================================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


def require_permission(permission: str):
    """
<<<<<<< HEAD
    Example:
        Depends(require_permission("manage:users"))
    """

    async def _checker(user: User = Depends(get_current_user)) -> User:
        granted = {
            p.name
            for role in (user.roles or [])
            for p in getattr(role, "permissions", [])
        }
        if permission not in granted:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"Missing permission: '{permission}'",
            )
        return user

    return _checker
=======
    Foydalanuvchi roliga biriktirilgan permission ni tekshiradi.
    """

    async def checker(user: User = Depends(get_active_user)) -> User:
        permissions = set()
        for role in user.roles:
            for p in getattr(role, "permissions", []):
                permissions.add(p.name)

        if permission not in permissions:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, f"'{permission}' no permission"
            )
        return user

    return checker
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
