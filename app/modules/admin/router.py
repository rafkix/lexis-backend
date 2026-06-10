import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.admin.service import AdminService
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.location.schemas import (
    DistrictCreateSchema,
    DistrictListSchema,
    DistrictSchema,
    RegionCreateSchema,
    RegionListSchema,
    RegionSchema,
    VillageCreateSchema,
    VillageListSchema,
    VillageSchema,
)

router = APIRouter(prefix="/admin", tags=["Admin"])
_admin_dep = Depends(require_roles("ADMIN"))


def _svc(db: AsyncSession) -> AdminService:
    return AdminService(db)


@router.get("/users", summary="Get all users (Admin)")
async def get_all_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_all_users(page, size, search, status_filter)


@router.get("/users/{user_id}", summary="Get user details (Admin)")
async def get_user_details(
    user_id: uuid.UUID,
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    result = await _svc(db).get_user_details(user_id)
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return result


@router.get("/users/{user_id}/dashboard", summary="Get user dashboard (Admin)")
async def get_user_dashboard(
    user_id: uuid.UUID,
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    result = await _svc(db).get_user_dashboard(user_id)
    if not result:
        raise HTTPException(status_code=404, detail="User not found")
    return result


@router.put("/users/{user_id}/status", summary="Update user status (Admin)")
async def update_user_status(
    user_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    new_status = payload.get("status") or payload.get("new_status")
    if not new_status:
        raise HTTPException(status_code=400, detail="status is required")
    if not await _svc(db).update_user_status(user_id, str(new_status)):
        raise HTTPException(status_code=404, detail="User not found")
    return {"success": True}


@router.put("/users/{user_id}/roles", summary="Update user roles (Admin)")
async def update_user_roles(
    user_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    roles = payload.get("roles") or payload.get("role_names")
    if not isinstance(roles, list):
        raise HTTPException(status_code=400, detail="roles must be a list")
    if not await _svc(db).update_user_roles(user_id, roles):
        raise HTTPException(status_code=404, detail="User not found")
    return {"success": True}


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete user (Admin)")
async def delete_user(
    user_id: uuid.UUID,
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    if not await _svc(db).delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/notifications/send", summary="Send notification to user (Admin)")
async def send_notification(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).send_notification_to_user(
        user_id=uuid.UUID(str(payload["user_id"])),
        title=payload["title"],
        message=payload["message"],
        notif_type=payload.get("type", payload.get("notif_type", "INFO")),
        data=payload.get("data"),
    )


@router.post("/notifications/broadcast", summary="Broadcast notification (Admin)")
async def broadcast_notification(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    user_ids = payload.get("user_ids")
    parsed_user_ids = [uuid.UUID(str(i)) for i in user_ids] if user_ids else None
    return await _svc(db).broadcast_notification(
        title=payload["title"],
        message=payload["message"],
        notif_type=payload.get("type", payload.get("notif_type", "INFO")),
        user_ids=parsed_user_ids,
        data=payload.get("data"),
    )


@router.get("/notifications/settings/{user_id}", summary="Get notification settings (Admin)")
async def get_notification_settings(
    user_id: uuid.UUID,
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_notification_settings(user_id)


@router.put("/notifications/settings/{user_id}", summary="Update notification settings (Admin)")
async def update_notification_settings(
    user_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    if not await _svc(db).update_notification_settings(user_id, payload):
        raise HTTPException(status_code=400, detail="Could not update settings")
    return {"success": True}


@router.post("/ads/send", summary="Send ad to users (Admin)")
async def send_ad(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).send_ad_to_users(
        user_ids=[uuid.UUID(str(i)) for i in payload.get("user_ids", [])],
        ad_title=payload["ad_title"],
        ad_content=payload["ad_content"],
        ad_url=payload.get("ad_url"),
        send_email=payload.get("send_email", True),
        send_telegram=payload.get("send_telegram", True),
    )


@router.post("/ads/broadcast", summary="Broadcast ad to all users (Admin)")
async def broadcast_ad(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).broadcast_ad(
        ad_title=payload["ad_title"],
        ad_content=payload["ad_content"],
        ad_url=payload.get("ad_url"),
        send_email=payload.get("send_email", True),
        send_telegram=payload.get("send_telegram", True),
    )


@router.post("/videos/send", summary="Send video notification (Admin)")
async def send_video(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).send_video_notification(
        user_ids=[uuid.UUID(str(i)) for i in payload.get("user_ids", [])],
        video_title=payload["video_title"],
        video_url=payload["video_url"],
        description=payload.get("description"),
    )


@router.get("/stats", summary="Get system statistics (Admin)")
async def get_stats(admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).get_system_stats()


@router.get("/summary", summary="Get admin summary dashboard")
async def get_summary(admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).get_admin_summary()


@router.get("/logs", summary="Get login logs (Admin)")
async def get_logs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_login_logs(page, size, user_id, action)


@router.get("/content/tests", summary="Get all IELTS reading tests (Admin)")
async def get_content_tests(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_all_tests(page, size, status_filter)


@router.get("/content/exams", summary="Get all exams (Admin)")
async def get_content_exams(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_all_exams_admin(page, size, status_filter)


@router.get("/content/exams/{exam_id}/registrations", summary="Get exam registrations (Admin)")
async def get_exam_registrations(
    exam_id: uuid.UUID,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_exam_registrations(exam_id, page, size)


@router.get("/payments", summary="Get all payments (Admin)")
async def get_payments(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_all_payments_admin(page, size, status_filter)


@router.put("/payments/{payment_id}/status", summary="Update payment status (Admin)")
async def update_payment_status(
    payment_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    new_status = payload.get("status") or payload.get("new_status")
    if not new_status:
        raise HTTPException(status_code=400, detail="status is required")
    if not await _svc(db).update_payment_status(payment_id, str(new_status)):
        raise HTTPException(status_code=404, detail="Payment not found")
    return {"success": True}


@router.get("/roles", summary="Get all roles (Admin)")
async def get_roles(admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).get_all_roles()


@router.post("/roles", summary="Create new role (Admin)")
async def create_role(
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).create_role(payload["name"], payload.get("description"))


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete role (Admin)")
async def delete_role(
    role_id: int,
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    if not await _svc(db).delete_role(role_id):
        raise HTTPException(status_code=404, detail="Role not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/subscriptions", summary="Get all subscriptions (Admin)")
async def get_subscriptions(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).get_all_subscriptions(page, size, status_filter)


@router.put("/subscriptions/{subscription_id}/status", summary="Update subscription status (Admin)")
async def update_subscription_status(
    subscription_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    new_status = payload.get("status") or payload.get("new_status")
    if not new_status:
        raise HTTPException(status_code=400, detail="status is required")
    if not await _svc(db).update_subscription_status(subscription_id, str(new_status)):
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"success": True}


@router.put("/subscriptions/{subscription_id}/extend", summary="Extend subscription (Admin)")
async def extend_subscription(
    subscription_id: uuid.UUID,
    payload: Dict[str, Any] = Body(...),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    days = int(payload.get("days", 0))
    if days <= 0:
        raise HTTPException(status_code=400, detail="days must be positive")
    if not await _svc(db).extend_subscription(subscription_id, days):
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"success": True}


@router.get("/regions", response_model=List[RegionListSchema], summary="[ADMIN] List regions")
async def list_regions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).list_regions(skip, limit)


@router.get("/regions/{region_id}", response_model=RegionSchema, summary="[ADMIN] Get region details")
async def get_region(region_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).get_region(region_id)
    if not result:
        raise HTTPException(status_code=404, detail="Region not found")
    return result


@router.post("/regions", response_model=RegionSchema, status_code=status.HTTP_201_CREATED, summary="[ADMIN] Create region")
async def create_region(payload: RegionCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).create_region(payload)


@router.put("/regions/{region_id}", response_model=RegionSchema, summary="[ADMIN] Update region")
async def update_region(region_id: int, payload: RegionCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).update_region(region_id, payload)
    if not result:
        raise HTTPException(status_code=404, detail="Region not found")
    return result


@router.delete("/regions/{region_id}", status_code=status.HTTP_204_NO_CONTENT, summary="[ADMIN] Delete region")
async def delete_region(region_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    if not await _svc(db).delete_region(region_id):
        raise HTTPException(status_code=404, detail="Region not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/districts", response_model=List[DistrictListSchema], summary="[ADMIN] List districts")
async def list_districts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    region_id: Optional[int] = Query(None),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).list_districts(skip, limit, region_id)


@router.get("/districts/{district_id}", response_model=DistrictSchema, summary="[ADMIN] Get district details")
async def get_district(district_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).get_district(district_id)
    if not result:
        raise HTTPException(status_code=404, detail="District not found")
    return result


@router.post("/districts", response_model=DistrictSchema, status_code=status.HTTP_201_CREATED, summary="[ADMIN] Create district")
async def create_district(payload: DistrictCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).create_district(payload)


@router.put("/districts/{district_id}", response_model=DistrictSchema, summary="[ADMIN] Update district")
async def update_district(district_id: int, payload: DistrictCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).update_district(district_id, payload)
    if not result:
        raise HTTPException(status_code=404, detail="District not found")
    return result


@router.delete("/districts/{district_id}", status_code=status.HTTP_204_NO_CONTENT, summary="[ADMIN] Delete district")
async def delete_district(district_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    if not await _svc(db).delete_district(district_id):
        raise HTTPException(status_code=404, detail="District not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/villages", response_model=List[VillageListSchema], summary="[ADMIN] List villages")
async def list_villages(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    district_id: Optional[int] = Query(None),
    admin: User = _admin_dep,
    db: AsyncSession = Depends(get_db),
):
    return await _svc(db).list_villages(skip, limit, district_id)


@router.get("/villages/{village_id}", response_model=VillageSchema, summary="[ADMIN] Get village details")
async def get_village(village_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).get_village(village_id)
    if not result:
        raise HTTPException(status_code=404, detail="Village not found")
    return result


@router.post("/villages", response_model=VillageSchema, status_code=status.HTTP_201_CREATED, summary="[ADMIN] Create village")
async def create_village(payload: VillageCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    return await _svc(db).create_village(payload)


@router.put("/villages/{village_id}", response_model=VillageSchema, summary="[ADMIN] Update village")
async def update_village(village_id: int, payload: VillageCreateSchema, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    result = await _svc(db).update_village(village_id, payload)
    if not result:
        raise HTTPException(status_code=404, detail="Village not found")
    return result


@router.delete("/villages/{village_id}", status_code=status.HTTP_204_NO_CONTENT, summary="[ADMIN] Delete village")
async def delete_village(village_id: int, admin: User = _admin_dep, db: AsyncSession = Depends(get_db)):
    if not await _svc(db).delete_village(village_id):
        raise HTTPException(status_code=404, detail="Village not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
