from typing import Optional, List
from pydantic import BaseModel, Field


# ── Lightweight (for list endpoints) ──


class RegionListSchema(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}


class DistrictListSchema(BaseModel):
    id: int
    name: str
    region_id: int
    model_config = {"from_attributes": True}


class VillageListSchema(BaseModel):
    id: int
    name: str
    district_id: int
    model_config = {"from_attributes": True}


# ── Nested (for detail endpoints, if needed) ──


class VillageSchema(BaseModel):
    id: int
    name: str
    district_id: int
    model_config = {"from_attributes": True}


class DistrictSchema(BaseModel):
    id: int
    name: str
    region_id: int
    model_config = {"from_attributes": True}


class RegionSchema(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}


# ── Create / Update ──


class RegionCreateSchema(BaseModel):
    name: str = Field(..., max_length=150)


class DistrictCreateSchema(BaseModel):
    name: str = Field(..., max_length=150)
    region_id: int


class VillageCreateSchema(BaseModel):
    name: str = Field(..., max_length=150)
    district_id: int
