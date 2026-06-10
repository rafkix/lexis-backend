from typing import List
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import json


class Settings(BaseSettings):
<<<<<<< HEAD
    ENV: str = "local"
    DEBUG: bool = False
    PROJECT_NAME: str = "Lexis Backend"

    DATABASE_URL: str = "sqlite+aiosqlite:///./lexis.db"

    JWT_SECRET: str = "change-me-to-a-very-long-secret-key-min-32-chars"
=======

    # =========================
    # ENV
    # =========================
    ENV: str = "local"
    DEBUG: bool = False
    PROJECT_NAME: str = "Lexis Auth Backend"

    # =========================
    # DATABASE
    # =========================
    DATABASE_URL: str

    # =========================
    # JWT
    # =========================
    JWT_SECRET: str
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_MINUTES: int = 15
    REFRESH_TOKEN_DAYS: int = 7

<<<<<<< HEAD
    GOOGLE_CLIENT_ID: str = ""

    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = ""

    MAIL_USERNAME: str = ""
    MAIL_PASSWORD: str = ""
    MAIL_FROM: str = "noreply@lexis.uz"
    MAIL_SERVER: str = "smtp.gmail.com"
    RESEND_API_KEY: str = ""

    ALLOWED_ORIGINS: List[str] = []

    SMS_GATEWAY_URL: str = ""

=======
    # =========================
    # GOOGLE
    # =========================
    GOOGLE_CLIENT_ID: str

    # =========================
    # TELEGRAM
    # =========================
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_BOT_USERNAME: str

    # =========================
    # MAIL
    # =========================
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_SERVER: str
    RESEND_API_KEY: str
    # =========================
    # CORS
    # =========================
    ALLOWED_ORIGINS: List[str] = []

    # =========================
    # SMS
    # =========================
    SMS_GATEWAY_URL: str

    # =========================
    # COOKIES
    # =========================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    COOKIE_DOMAIN: str = "localhost"
    COOKIE_SECURE: bool = False
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = "lax"

<<<<<<< HEAD
    FRONTEND_URL: str = "http://localhost:3000"
    INTERNAL_API_TOKEN: str = "internal-token"
=======
    # =========================
    # INTERNAL API
    # =========================
    INTERNAL_API_TOKEN: str
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

<<<<<<< HEAD
=======
    # =========================
    # VALIDATORS
    # =========================
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if not v:
            return []
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return [i.strip() for i in v.split(",")]
        return v

    @model_validator(mode="after")
    def validate_jwt_secret(self):
        if len(self.JWT_SECRET) < 32:
<<<<<<< HEAD
            raise ValueError("JWT_SECRET kamida 32 ta belgi bo'lishi kerak")
        if self.is_production:
            insecure_values = {
                "change-me-to-a-very-long-secret-key-min-32-chars",
                "internal-token",
                "internal-secret",
            }
            if self.DEBUG:
                raise ValueError("Production muhitida DEBUG=false bo'lishi kerak")
            if self.JWT_SECRET in insecure_values:
                raise ValueError("Production uchun xavfsiz JWT_SECRET kiriting")
            if (
                self.INTERNAL_API_TOKEN in insecure_values
                or len(self.INTERNAL_API_TOKEN) < 32
            ):
                raise ValueError("Production uchun kuchli INTERNAL_API_TOKEN kiriting")
            if not self.COOKIE_SECURE:
                raise ValueError("Production muhitida COOKIE_SECURE=true bo'lishi kerak")
        return self

=======
            raise ValueError("JWT_SECRET minimum 32 belgi bo'lishi kerak")
        return self

    # =========================
    # PROPERTIES
    # =========================
    @property
    def jwt_secret(self) -> str:
        return self.JWT_SECRET

    @property
    def telegram_token(self) -> str:
        return self.TELEGRAM_BOT_TOKEN

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    @property
    def is_production(self) -> bool:
        return self.ENV == "production"


settings = Settings()
