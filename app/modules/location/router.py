from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status, Query
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.location.models import Region, District, Village
from app.modules.location.schemas import (
    RegionListSchema,
    DistrictListSchema,
    VillageListSchema,
    RegionSchema,
    DistrictSchema,
    VillageSchema,
    RegionCreateSchema,
    DistrictCreateSchema,
    VillageCreateSchema,
)

router = APIRouter(prefix="/location", tags=["Location"])


# ── Regions ──────────────────────────────────────────────────


@router.get("/regions", response_model=List[RegionListSchema])
async def list_regions(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
):
    result = await db.execute(
        select(Region).order_by(Region.id).offset(skip).limit(limit)
    )
    return result.scalars().all()


@router.post(
    "/regions",
    response_model=RegionSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def create_region(
    payload: RegionCreateSchema, db: AsyncSession = Depends(get_db)
):
    region = Region(name=payload.name)
    db.add(region)
    await db.commit()
    await db.refresh(region)
    return region


@router.put(
    "/regions/{region_id}",
    response_model=RegionSchema,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def update_region(
    region_id: int, payload: RegionCreateSchema, db: AsyncSession = Depends(get_db)
):
    region = (
        await db.execute(select(Region).where(Region.id == region_id))
    ).scalar_one_or_none()
    if not region:
        raise HTTPException(404, "Region not found")
    region.name = payload.name
    await db.commit()
    await db.refresh(region)
    return region


@router.delete(
    "/regions/{region_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def delete_region(region_id: int, db: AsyncSession = Depends(get_db)):
    if not (
        await db.execute(select(Region).where(Region.id == region_id))
    ).scalar_one_or_none():
        raise HTTPException(404, "Region not found")
    await db.execute(delete(Region).where(Region.id == region_id))
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Districts ─────────────────────────────────────────────────


@router.get("/districts", response_model=List[DistrictListSchema])
async def list_districts(
    db: AsyncSession = Depends(get_db),
    region_id: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    query = select(District).order_by(District.id)
    if region_id:
        query = query.where(District.region_id == region_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@router.post(
    "/districts",
    response_model=DistrictSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def create_district(
    payload: DistrictCreateSchema, db: AsyncSession = Depends(get_db)
):
    if not (
        await db.execute(select(Region).where(Region.id == payload.region_id))
    ).scalar_one_or_none():
        raise HTTPException(404, "Region not found")
    district = District(name=payload.name, region_id=payload.region_id)
    db.add(district)
    await db.commit()
    await db.refresh(district)
    return district


@router.put(
    "/districts/{district_id}",
    response_model=DistrictSchema,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def update_district(
    district_id: int, payload: DistrictCreateSchema, db: AsyncSession = Depends(get_db)
):
    district = (
        await db.execute(select(District).where(District.id == district_id))
    ).scalar_one_or_none()
    if not district:
        raise HTTPException(404, "District not found")
    district.name = payload.name
    district.region_id = payload.region_id
    await db.commit()
    await db.refresh(district)
    return district


@router.delete(
    "/districts/{district_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def delete_district(district_id: int, db: AsyncSession = Depends(get_db)):
    if not (
        await db.execute(select(District).where(District.id == district_id))
    ).scalar_one_or_none():
        raise HTTPException(404, "District not found")
    await db.execute(delete(District).where(District.id == district_id))
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ── Villages ──────────────────────────────────────────────────


@router.get("/villages", response_model=List[VillageListSchema])
async def list_villages(
    db: AsyncSession = Depends(get_db),
    district_id: int | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
):
    query = select(Village).order_by(Village.id)
    if district_id:
        query = query.where(Village.district_id == district_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


@router.post(
    "/villages",
    response_model=VillageSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def create_village(
    payload: VillageCreateSchema, db: AsyncSession = Depends(get_db)
):
    if not (
        await db.execute(select(District).where(District.id == payload.district_id))
    ).scalar_one_or_none():
        raise HTTPException(404, "District not found")
    village = Village(name=payload.name, district_id=payload.district_id)
    db.add(village)
    await db.commit()
    await db.refresh(village)
    return village


@router.put(
    "/villages/{village_id}",
    response_model=VillageSchema,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def update_village(
    village_id: int, payload: VillageCreateSchema, db: AsyncSession = Depends(get_db)
):
    village = (
        await db.execute(select(Village).where(Village.id == village_id))
    ).scalar_one_or_none()
    if not village:
        raise HTTPException(404, "Village not found")
    village.name = payload.name
    village.district_id = payload.district_id
    await db.commit()
    await db.refresh(village)
    return village


@router.delete(
    "/villages/{village_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def delete_village(village_id: int, db: AsyncSession = Depends(get_db)):
    if not (
        await db.execute(select(Village).where(Village.id == village_id))
    ).scalar_one_or_none():
        raise HTTPException(404, "Village not found")
    await db.execute(delete(Village).where(Village.id == village_id))
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
