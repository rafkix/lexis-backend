import uuid
<<<<<<< HEAD
import logging

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
=======
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.types import TypeDecorator
from sqlalchemy.dialects.sqlite import CHAR

<<<<<<< HEAD
from app.core.config import settings

# ════════════════════════════════════════════════════════════════
# LOGGING
# ════════════════════════════════════════════════════════════════

logging.getLogger("aiosqlite").setLevel(logging.WARNING)
logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

# ════════════════════════════════════════════════════════════════
# DATABASE ENGINE
# ════════════════════════════════════════════════════════════════

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # SQL spamni o‘chiradi
    future=True,
    pool_pre_ping=True,
    connect_args=(
        {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
    ),
)

# ════════════════════════════════════════════════════════════════
# SESSION
# ════════════════════════════════════════════════════════════════

=======
# ✅ FIX: settings dan import qilamiz — hardcode yo'q
from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True,
    # SQLite uchun zarur sozlama (PostgreSQL da e'tiborga olinmaydi)
    connect_args={"check_same_thread": False}
    if "sqlite" in settings.DATABASE_URL
    else {},
)

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
<<<<<<< HEAD
    autoflush=False,
    autocommit=False,
)

# ════════════════════════════════════════════════════════════════
# BASE MODEL
# ════════════════════════════════════════════════════════════════

Base = declarative_base()

# ════════════════════════════════════════════════════════════════
# UUID TYPE
# SQLite + PostgreSQL compatible
# ════════════════════════════════════════════════════════════════


class UUIDType(TypeDecorator):
=======
)

Base = declarative_base()


# ─── Markaziy UUID yordamchi ──────────────────────────────────────────────────
# billing, notifications va boshqa modullar shu bitta UUIDType ni ishlatadi.
# auth/models.py dagi sqlalchemy.types.Uuid bilan bir xil natija beradi.
class UUIDType(TypeDecorator):
    """UUID → 32-xonali hex string (SQLite va PostgreSQL bilan mos)."""

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    impl = CHAR(32)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
<<<<<<< HEAD

        if isinstance(value, uuid.UUID):
            return value.hex

=======
        if isinstance(value, uuid.UUID):
            return value.hex
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        return uuid.UUID(str(value)).hex

    def process_result_value(self, value, dialect):
        if value is None:
            return None
<<<<<<< HEAD

        return uuid.UUID(value)


# ════════════════════════════════════════════════════════════════
# DATABASE DEPENDENCY
# ════════════════════════════════════════════════════════════════


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()

=======
        return uuid.UUID(value)


async def get_db() -> AsyncSession:  # type: ignore[return]
    async with AsyncSessionLocal() as session:
        try:
            yield session
            # ✅ NOTE: service lar o'z commit() larini chaqiradi.
            #    Bu yerda commit() ikkilamchi bo'lmasligi uchun
            #    faqat rollback saqlanadi — commit olib tashlandi.
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        except Exception:
            await session.rollback()
            raise

<<<<<<< HEAD
        finally:
            await session.close()


# ════════════════════════════════════════════════════════════════
# SQLITE SAFE MIGRATION HELPERS
# ════════════════════════════════════════════════════════════════


async def add_column_if_not_exists(
    conn,
    table_name: str,
    column_name: str,
    ddl: str,
):
    result = await conn.execute(text(f"PRAGMA table_info({table_name})"))

    columns = {row[1] for row in result.fetchall()}

    if column_name not in columns:
        await conn.execute(text(ddl))


# ════════════════════════════════════════════════════════════════
# DATABASE INITIALIZATION
# ════════════════════════════════════════════════════════════════


async def init_db() -> None:
    async with engine.begin() as conn:
        # create tables
        await conn.run_sync(Base.metadata.create_all)

        # sqlite-only manual migrations
        if "sqlite" in settings.DATABASE_URL:
            await add_column_if_not_exists(
                conn,
                "users",
                "xp",
                """
                ALTER TABLE users
                ADD COLUMN xp INTEGER NOT NULL DEFAULT 0
                """,
            )

            await add_column_if_not_exists(
                conn,
                "users",
                "level",
                """
                ALTER TABLE users
                ADD COLUMN level INTEGER NOT NULL DEFAULT 1
                """,
            )

            await add_column_if_not_exists(
                conn,
                "users",
                "streak",
                """
                ALTER TABLE users
                ADD COLUMN streak INTEGER NOT NULL DEFAULT 0
                """,
            )

            await add_column_if_not_exists(
                conn,
                "users",
                "referral_code",
                """
                ALTER TABLE users
                ADD COLUMN referral_code VARCHAR(32)
                """,
            )

            await add_column_if_not_exists(
                conn,
                "users",
                "referred_by_id",
                """
                ALTER TABLE users
                ADD COLUMN referred_by_id CHAR(32)
                """,
            )

            # indexes
            await conn.execute(
                text(
                    """
                    CREATE UNIQUE INDEX IF NOT EXISTS
                    ix_users_referral_code
                    ON users (referral_code)
                    """
                )
            )

            await conn.execute(
                text(
                    """
                    CREATE INDEX IF NOT EXISTS
                    ix_users_referred_by_id
                    ON users (referred_by_id)
                    """
                )
            )
=======

async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
