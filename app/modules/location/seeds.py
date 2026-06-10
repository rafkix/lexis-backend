import json
from pathlib import Path
from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.modules.location.models import Region, District, Village

BASE = Path(__file__).parent / "data"


async def seed_locations() -> None:
    """Server startup da bir marta ishga tushadi. INSERT OR IGNORE bilan xavfsiz."""
    async with AsyncSessionLocal() as db:
        # ── Regions ──
        region_count = (
            await db.execute(select(func.count()).select_from(Region))
        ).scalar()
        if not region_count:
            with open(BASE / "regions.json", encoding="utf-8-sig") as f:
                regions = json.load(f)
            await db.execute(
                text("INSERT OR IGNORE INTO regions (id, name) VALUES (:id, :name)"),
                [{"id": r["id"], "name": r["name"]} for r in regions],
            )

        # ── Districts ──
        district_count = (
            await db.execute(select(func.count()).select_from(District))
        ).scalar()
        if not district_count:
            with open(BASE / "districts.json", encoding="utf-8-sig") as f:
                districts = json.load(f)
            await db.execute(
                text(
                    "INSERT OR IGNORE INTO districts (id, name, region_id) VALUES (:id, :name, :region_id)"
                ),
                [
                    {"id": d["id"], "name": d["name"], "region_id": d["region_id"]}
                    for d in districts
                ],
            )

        # ── Villages (500 tadan batch) ──
        village_count = (
            await db.execute(select(func.count()).select_from(Village))
        ).scalar()
        if not village_count:
            with open(BASE / "villages.json", encoding="utf-8-sig") as f:
                villages = json.load(f)
            for i in range(0, len(villages), 500):
                batch = villages[i : i + 500]
                await db.execute(
                    text(
                        "INSERT OR IGNORE INTO villages (id, name, district_id) VALUES (:id, :name, :district_id)"
                    ),
                    [
                        {
                            "id": v["id"],
                            "name": v["name"],
                            "district_id": v["district_id"],
                        }
                        for v in batch
                    ],
                )

        await db.commit()
