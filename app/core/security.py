<<<<<<< HEAD
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
=======
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from passlib.context import CryptContext
from jose import jwt, JWTError
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from fastapi import HTTPException, status

from app.core.config import settings

<<<<<<< HEAD
=======
# Password hashing context
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
<<<<<<< HEAD
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> tuple[bool, bool]:
    """
    Returns (is_valid, needs_rehash).
    needs_rehash=True bo'lsa, parolni qayta hash qilish kerak.
    """
    try:
        is_valid = pwd_context.verify(plain, hashed)
        needs_rehash = pwd_context.needs_update(hashed)
=======
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> tuple[bool, bool]:
    """
    Verify password against hash.
    Returns: (is_valid, needs_rehash)
    """
    try:
        is_valid = pwd_context.verify(plain_password, hashed_password)
        needs_rehash = pwd_context.needs_update(hashed_password)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return is_valid, needs_rehash
    except Exception:
        return False, False


def create_access_token(
<<<<<<< HEAD
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_MINUTES)
    )
    to_encode.update(
        {"exp": expire, "iat": datetime.now(timezone.utc), "type": "access"}
    )
=======
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create JWT access token."""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_MINUTES
        )

    to_encode.update(
        {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "access",
        }
    )

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


def create_refresh_token(
<<<<<<< HEAD
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(days=settings.REFRESH_TOKEN_DAYS)
    )
    to_encode.update(
        {"exp": expire, "iat": datetime.now(timezone.utc), "type": "refresh"}
    )
=======
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create JWT refresh token."""
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_DAYS
        )

    to_encode.update(
        {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "refresh",
        }
    )

    # ✅ FIX: settings.JWT_ALGORITHM → settings.ALGORITHM
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Dict[str, Any]:
<<<<<<< HEAD
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token yaroqsiz yoki muddati tugagan",
            headers={"WWW-Authenticate": "Bearer"},
        )


def hash_token_sha256(value: str) -> str:
    """
    Session refresh token uchun SHA-256 hash.
    Refresh token tasodifiy va uzun (64 bytes urlsafe) — bcrypt shart emas.
    SHA-256 ancha tez va session token uchun yetarli darajada xavfsiz.

    FIX: avvalgi versiyada bcrypt ishlatilgan edi — bu har verifikatsiyada
    ~100ms sarflaydi. SHA-256 esa <1ms.
    """
    return hashlib.sha256(value.encode()).hexdigest()


def verify_token_sha256(value: str, hashed: str) -> bool:
    """Timing-safe SHA-256 taqqoslash."""
    expected = hash_token_sha256(value)
    return hmac.compare_digest(expected, hashed)


def hash_otp(code: str) -> str:
    """OTP uchun SHA-256 (5 daqiqalik kod uchun yetarli)."""
    return hashlib.sha256(code.encode()).hexdigest()


def verify_otp(code: str, hashed: str) -> bool:
    return hmac.compare_digest(hash_otp(code), hashed)
=======
    """Decode and validate JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
