import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, ForeignKey, UniqueConstraint, DateTime, Integer
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.types import Uuid as UuidType
from app.core.database import Base

# =====================================================
# 📍 REGION
# =====================================================

class Region(Base):
    __tablename__ = "regions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    districts: Mapped[list["District"]] = relationship(
        back_populates="region", cascade="all, delete-orphan"
    )

# =====================================================
# 🏘️ DISTRICT
# =====================================================

class District(Base):
    __tablename__ = "districts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    region_id: Mapped[int] = mapped_column(ForeignKey("regions.id"), nullable=False)

    region: Mapped[Region] = relationship(back_populates="districts")
    villages: Mapped[list["Village"]] = relationship(
        back_populates="district", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("region_id", "name"),)

# =====================================================
# 🏡 VILLAGE
# =====================================================

class Village(Base):
    __tablename__ = "villages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id"), nullable=False)

    district: Mapped[District] = relationship(back_populates="villages")

    __table_args__ = (UniqueConstraint("district_id", "name"),)

# =====================================================
# 👤 USER EXTENSION (location foreign keys)
# =====================================================

# This file only defines location tables. The User model will be extended in its own file.
