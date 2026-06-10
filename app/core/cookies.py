from fastapi import Response
from app.core.config import settings


<<<<<<< HEAD
def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
=======
def set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    response.set_cookie(
        key="access_token",
        value=access_token,
        domain=settings.COOKIE_DOMAIN,
        path="/",
        httponly=settings.COOKIE_HTTPONLY,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=60 * settings.ACCESS_TOKEN_MINUTES,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        domain=settings.COOKIE_DOMAIN,
        path="/",
        httponly=settings.COOKIE_HTTPONLY,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=60 * 60 * 24 * settings.REFRESH_TOKEN_DAYS,
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(key="access_token", domain=settings.COOKIE_DOMAIN, path="/")
    response.delete_cookie(key="refresh_token", domain=settings.COOKIE_DOMAIN, path="/")
