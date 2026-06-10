# app/modules/billing/router.py
import uuid
<<<<<<< HEAD
import os
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.billing.dependencies import get_billing_service
from app.modules.billing.service import BillingService, PAYMENT_PROOF_DIR
=======
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException, status
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.billing.dependencies import get_billing_service
from app.modules.billing.service import BillingService
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from app.modules.billing.schemas import (
    PlanOut,
    PlanCreate,
    PlanUpdate,
    SubscriptionOut,
<<<<<<< HEAD
    SubscriptionUpdate,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    SubscribeRequest,
    CancelRequest,
    SubscriptionRequestOut,
    SubscriptionRequestCreate,
    SubscriptionRequestReview,
    PaginatedSubscriptionRequests,
    PaymentOut,
    PaginatedPayments,
    ManualPaymentCreate,
    PromoCodeOut,
    PromoCodeCreate,
    PromoCodeUpdate,
    PromoCodeValidateRequest,
    PromoCodeValidateOut,
    PaginatedPromoCodes,
<<<<<<< HEAD
    QuoteRequest,
    QuoteOut,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
from app.modules.billing.models import PaymentStatus, SubscriptionRequestStatus

# ─── Shared response doc blocks ───────────────────────────────────────────────

_400 = {400: {"description": "Bad request — invalid input or business rule violation."}}
_401 = {401: {"description": "Not authenticated — Bearer token missing or invalid."}}
_403 = {403: {"description": "Forbidden — admin role required."}}
_404 = {404: {"description": "Not found — the requested resource does not exist."}}
_422 = {
    422: {
        "description": "Validation error — request body or query params are malformed."
    }
}

_auth = {**_401}
_admin = {**_401, **_403}
_crud = {**_400, **_401, **_403, **_404}

_admin_deps = [Depends(require_roles("ADMIN"))]

# ══════════════════════════════════════════════════════════════════════
# Single router  →  /billing/...
# ══════════════════════════════════════════════════════════════════════

router = APIRouter(prefix="/billing", tags=["Billing"])


# ─────────────────────────────────────────────────────────────────────
<<<<<<< HEAD
# QUOTE
# ─────────────────────────────────────────────────────────────────────


@router.post(
    "/quote",
    response_model=QuoteOut,
    summary="Get price estimate for a plan",
    description=(
        "Returns an estimated price (including currency) for the selected plan and "
        "usage quantity. No payment is performed."
    ),
    responses={
        200: {"description": "Quote returned successfully."},
        **_400,
        **_404,
    },
)
async def get_quote(
    request: QuoteRequest,
    service: BillingService = Depends(get_billing_service),
):
    plan = await service.get_plan_by_slug(request.plan_slug)
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found.")
    usage = request.usage
    estimated_price = plan.price * usage
    return QuoteOut(
        estimated_price=estimated_price,
        currency=plan.currency,
        details=f"Estimated price for {usage} unit(s) of plan '{plan.name}'.",
    )


# ─────────────────────────────────────────────────────────────────────
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
# PLANS — Public
# ─────────────────────────────────────────────────────────────────────


@router.get(
    "/plans",
    response_model=list[PlanOut],
    summary="List active plans",
    description="Returns all publicly available (active) subscription plans. No authentication required.",
<<<<<<< HEAD
    responses={200: {"description": "List of active plans returned successfully."}},
=======
    responses={
        200: {"description": "List of active plans returned successfully."},
    },
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
async def list_plans(
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_plans(only_active=True)


@router.get(
    "/plans/{slug}",
    response_model=PlanOut,
    summary="Get plan by slug",
    description="Returns a single active plan by its unique slug. No authentication required.",
    responses={
        200: {"description": "Plan returned successfully."},
        **_404,
    },
)
async def get_plan(
    slug: str,
    service: BillingService = Depends(get_billing_service),
):
    plan = await service.get_plan_by_slug(slug)
    if not plan:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Plan not found.")
    return plan


# ─────────────────────────────────────────────────────────────────────
# PLANS — Admin
# ─────────────────────────────────────────────────────────────────────


@router.post(
    "/admin/plans",
    response_model=PlanOut,
    status_code=status.HTTP_201_CREATED,
    summary="[Admin] Create a plan",
    description="Creates a new subscription plan. Slug must be unique. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        201: {"description": "Plan created successfully."},
        **_400,
        **_admin,
        **_422,
    },
)
async def create_plan(
    data: PlanCreate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.create_plan(data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch(
    "/admin/plans/{plan_id}",
    response_model=PlanOut,
    summary="[Admin] Update a plan",
    description="Partially updates a subscription plan by ID. Only provided fields are changed. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Plan updated successfully."},
        **_crud,
        **_422,
    },
)
async def update_plan(
    plan_id: uuid.UUID,
    data: PlanUpdate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.update_plan(plan_id, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/admin/plans/{plan_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="[Admin] Delete a plan",
<<<<<<< HEAD
    description=(
        "Deletes a subscription plan by ID. "
        "Plans with active subscribers cannot be deleted. **Requires admin role.**"
    ),
=======
    description="Deletes a subscription plan by ID. Plans with active subscribers cannot be deleted. **Requires admin role.**",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    dependencies=_admin_deps,
    responses={
        204: {"description": "Plan deleted successfully. No content returned."},
        **_400,
        **_admin,
        **_404,
    },
)
async def delete_plan(
    plan_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    try:
        await service.delete_plan(plan_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# PROMO CODES — Public (validate only)
# ─────────────────────────────────────────────────────────────────────


@router.post(
    "/promo-codes/validate",
    response_model=PromoCodeValidateOut,
    summary="Validate a promo code",
    description=(
        "Checks whether a promo code is valid for the given plan. "
        "Returns the discount amount and final price. "
        "The promo code is **not consumed** at this step — it is applied only on subscribe. "
<<<<<<< HEAD
        "Authentication required. "
        "Returns valid:false (HTTP 200) for invalid codes, HTTP 400 only for bad plan_slug."
    ),
    responses={
        200: {
            "description": "Promo code validation result returned (valid or invalid)."
        },
=======
        "Authentication required."
    ),
    responses={
        200: {"description": "Promo code is valid. Discount details returned."},
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        **_400,
        **_auth,
        **_422,
    },
)
async def validate_promo_code(
    data: PromoCodeValidateRequest,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.validate_promo_code(data.code, data.plan_slug, user.id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# PROMO CODES — Admin (CRUD)
# ─────────────────────────────────────────────────────────────────────


@router.get(
    "/admin/promo-codes",
    response_model=PaginatedPromoCodes,
    summary="[Admin] List promo codes",
    description="Returns a paginated list of all promo codes. Filter by active status. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Paginated promo code list returned successfully."},
        **_admin,
    },
)
async def list_promo_codes(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    only_active: bool = Query(False, description="Return only active promo codes"),
    service: BillingService = Depends(get_billing_service),
):
    return await service.list_promo_codes(page, size, only_active)


@router.get(
    "/admin/promo-codes/{promo_id}",
    response_model=PromoCodeOut,
    summary="[Admin] Get promo code by ID",
    description="Returns a single promo code by its UUID. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Promo code returned successfully."},
        **_admin,
        **_404,
    },
)
async def get_promo_code(
    promo_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    promo = await service.get_promo_code_by_id(promo_id)
    if not promo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Promo code not found.")
    return promo


@router.post(
    "/admin/promo-codes",
    response_model=PromoCodeOut,
    status_code=status.HTTP_201_CREATED,
    summary="[Admin] Create a promo code",
    description="Creates a new promo code with discount rules and optional expiry. Code must be unique. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        201: {"description": "Promo code created successfully."},
        **_400,
        **_admin,
        **_422,
    },
)
async def create_promo_code(
    data: PromoCodeCreate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.create_promo_code(data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch(
    "/admin/promo-codes/{promo_id}",
    response_model=PromoCodeOut,
    summary="[Admin] Update a promo code",
    description="Partially updates a promo code by ID. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Promo code updated successfully."},
        **_crud,
        **_422,
    },
)
async def update_promo_code(
    promo_id: uuid.UUID,
    data: PromoCodeUpdate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.update_promo_code(promo_id, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/admin/promo-codes/{promo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="[Admin] Delete a promo code",
    description="Permanently deletes a promo code by ID. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        204: {"description": "Promo code deleted. No content returned."},
        **_400,
        **_admin,
        **_404,
    },
)
async def delete_promo_code(
    promo_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    try:
        await service.delete_promo_code(promo_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# SUBSCRIPTIONS — Auth
# ─────────────────────────────────────────────────────────────────────


@router.get(
    "/subscription",
<<<<<<< HEAD
    response_model=SubscriptionOut | None,
    summary="Get my active subscription",
    description="Returns the authenticated user's current active subscription.",
    responses={
        200: {"description": "Active subscription returned."},
=======
    response_model=Optional[SubscriptionOut],
    summary="Get my active subscription",
    description="Returns the authenticated user's current active subscription, or `null` if none exists.",
    responses={
        200: {
            "description": "Active subscription returned (or null if not subscribed)."
        },
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        **_auth,
    },
)
async def my_subscription(
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_active_subscription(user.id)


@router.get(
    "/subscription/history",
    response_model=list[SubscriptionOut],
    summary="Get subscription history",
    description="Returns all past and present subscriptions for the authenticated user, ordered by creation date descending.",
    responses={
        200: {"description": "Subscription history returned successfully."},
        **_auth,
    },
)
async def subscription_history(
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_user_subscriptions(user.id)


@router.post(
<<<<<<< HEAD
    "/subscription",
=======
    "/subscribe",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    response_model=SubscriptionOut,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe to a plan",
    description=(
        "Creates a new subscription for the authenticated user. "
        "Optionally include a `promo_code` in the request body to apply a discount — "
        "the code is validated and consumed at this step."
    ),
    responses={
        201: {"description": "Subscription created successfully."},
        **_400,
        **_auth,
        **_422,
    },
)
async def subscribe(
    data: SubscribeRequest,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    try:
        subscription, _ = await service.subscribe(user, data)
        return subscription
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


<<<<<<< HEAD
# FIX #1: DELETE body bilan ishonchsiz — POST /subscription/cancel ga o'zgartirildi.
# HTTP standart bo'yicha DELETE so'rovda request body bo'lmasligi kerak;
# ko'p proxy, gateway va client lar uni o'chirib yuboradi.
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
@router.post(
    "/subscription/cancel",
    response_model=SubscriptionOut,
    summary="Cancel active subscription",
    description=(
        "Cancels the authenticated user's active subscription. "
        "The subscription remains accessible until the end of the current billing period."
    ),
    responses={
        200: {"description": "Subscription cancelled successfully."},
        **_400,
        **_auth,
<<<<<<< HEAD
        **_404,
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    },
)
async def cancel_subscription(
    data: CancelRequest,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.cancel_subscription(user.id, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# SUBSCRIPTION REQUESTS — Screenshot / manual payment flow
# ─────────────────────────────────────────────────────────────────────


@router.post(
    "/subscription-requests",
    response_model=SubscriptionRequestOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a subscription request",
    description=(
<<<<<<< HEAD
        "User selects a plan and uploads a payment screenshot (base64) for manual verification. "
=======
        "User selects a plan and uploads a bank transfer screenshot for manual verification. "
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        "Optionally include a `promo_code` — the discount is recorded on the request and "
        "applied to the payment once an admin approves it."
    ),
    responses={
        201: {
            "description": "Subscription request submitted successfully. Awaiting admin review."
        },
        **_400,
        **_auth,
        **_422,
    },
)
async def create_subscription_request(
    data: SubscriptionRequestCreate,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.create_subscription_request(user, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
<<<<<<< HEAD
    "/subscription-requests",
=======
    "/subscription-requests/my",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    response_model=PaginatedSubscriptionRequests,
    summary="List my subscription requests",
    description="Returns a paginated list of the authenticated user's own subscription requests.",
    responses={
        200: {"description": "Paginated list of user's subscription requests."},
        **_auth,
    },
)
async def my_subscription_requests(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_my_requests(user.id, page, size)


@router.get(
    "/subscription-requests/{request_id}",
    response_model=SubscriptionRequestOut,
    summary="Get a subscription request",
    description=(
        "Returns a single subscription request by ID. "
        "Users can only view their own requests; admins can view any request."
    ),
    responses={
        200: {"description": "Subscription request returned successfully."},
        **_auth,
        403: {"description": "Forbidden — this request belongs to another user."},
        **_404,
    },
)
async def get_subscription_request(
    request_id: uuid.UUID,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    req = await service.get_request_by_id(request_id)
    if not req:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail="Subscription request not found."
        )
<<<<<<< HEAD

    # FIX #2: user.roles lazy load async session da MissingGreenlet xatosi beradi.
    # roles ni eager load qilish uchun user ni qayta fetch qilamiz.
    user_result = await service.db.execute(
        select(User).options(selectinload(User.roles)).where(User.id == user.id)
    )
    user_with_roles = user_result.scalar_one()
    role_names = {r.name.lower() for r in (user_with_roles.roles or [])}

    if req.user_id != user.id and "admin" not in role_names:
=======
    if req.user_id != user.id and "admin" not in (user.roles or []):
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, detail="You do not have access to this request."
        )
    return req


@router.get(
<<<<<<< HEAD
    "/subscription-requests/{request_id}/proof",
    summary="Download a subscription request payment proof",
    responses={
        200: {"description": "Payment proof file returned."},
        **_auth,
        403: {"description": "Forbidden â€” this request belongs to another user."},
        **_404,
    },
)
async def get_subscription_request_proof(
    request_id: uuid.UUID,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    req = await service.get_request_by_id(request_id)
    if not req:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail="Subscription request not found."
        )

    user_result = await service.db.execute(
        select(User).options(selectinload(User.roles)).where(User.id == user.id)
    )
    user_with_roles = user_result.scalar_one()
    role_names = {r.name.lower() for r in (user_with_roles.roles or [])}

    if req.user_id != user.id and "admin" not in role_names:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, detail="You do not have access to this proof."
        )

    if req.screenshot_url == "manual-confirmation":
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="No proof file uploaded.")

    proof_path = req.screenshot_url
    if proof_path.startswith("/static/payment-proofs/"):
        proof_path = proof_path.lstrip("/")

    abs_path = os.path.abspath(proof_path)
    allowed_roots = [
        os.path.abspath(PAYMENT_PROOF_DIR),
        os.path.abspath(os.path.join("static", "payment-proofs")),
    ]
    if not any(
        abs_path == root or abs_path.startswith(root + os.sep) for root in allowed_roots
    ):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Proof file not found.")

    if not os.path.isfile(abs_path):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Proof file not found.")

    return FileResponse(abs_path)


@router.get(
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    "/admin/subscription-requests",
    response_model=PaginatedSubscriptionRequests,
    summary="[Admin] List all subscription requests",
    description="Returns a paginated list of all subscription requests across all users. Filter by status. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Paginated list of all subscription requests."},
        **_admin,
    },
)
async def all_subscription_requests(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
<<<<<<< HEAD
    # FIX #4: alias="status" olib tashlandi — OpenAPI da chalkashlik chiqarmaslik uchun
    # query param nomi to'g'ridan-to'g'ri "status" bo'ladi.
    status: Optional[SubscriptionRequestStatus] = Query(
        None, description="Filter by request status"
    ),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_all_requests(page, size, status)
=======
    request_status: Optional[SubscriptionRequestStatus] = Query(
        None, alias="status", description="Filter by request status"
    ),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_all_requests(page, size, request_status)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.post(
    "/admin/subscription-requests/{request_id}/review",
    response_model=SubscriptionRequestOut,
    summary="[Admin] Review a subscription request",
    description=(
        "Approves or rejects a pending subscription request. "
        "On approval, the discounted payment is created and the subscription is activated. "
        "**Requires admin role.**"
    ),
    dependencies=_admin_deps,
    responses={
        200: {"description": "Request reviewed successfully."},
        **_400,
        **_admin,
        **_404,
    },
)
async def review_subscription_request(
    request_id: uuid.UUID,
    data: SubscriptionRequestReview,
    admin: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.review_subscription_request(request_id, admin, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


<<<<<<< HEAD
@router.delete(
    "/admin/subscription-requests/{request_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="[Admin] Delete a subscription request",
    description="Deletes a subscription request. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        204: {"description": "Request deleted successfully."},
        **_admin,
        **_404,
    },
)
async def delete_subscription_request(
    request_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    try:
        await service.delete_subscription_request(request_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


# ─────────────────────────────────────────────────────────────────────
# SUBSCRIPTIONS — Admin
# ─────────────────────────────────────────────────────────────────────


@router.patch(
    "/admin/subscriptions/{subscription_id}",
    response_model=SubscriptionOut,
    summary="[Admin] Update a subscription",
    description="Updates subscription details. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Subscription updated successfully."},
        **_crud,
        **_422,
    },
)
async def update_subscription(
    subscription_id: uuid.UUID,
    data: SubscriptionUpdate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        # FIX #3: mode="python" enum larni enum instance sifatida saqlaydi —
        # SQLAlchemy enum kolonlari bilan to'g'ri ishlaydi.
        return await service.update_subscription(
            subscription_id, data.model_dump(exclude_unset=True, mode="python")
        )
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/admin/subscriptions/{subscription_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="[Admin] Delete a subscription",
    description="Deletes a subscription record. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        204: {"description": "Subscription deleted successfully."},
        **_admin,
        **_404,
    },
)
async def delete_subscription(
    subscription_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    try:
        await service.delete_subscription(subscription_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
# ─────────────────────────────────────────────────────────────────────
# PAYMENTS — Auth
# ─────────────────────────────────────────────────────────────────────


@router.get(
    "/payments",
    response_model=PaginatedPayments,
    summary="List my payments",
    description="Returns a paginated list of the authenticated user's payment history. Optionally filter by payment status.",
    responses={
        200: {"description": "Paginated payment history returned successfully."},
        **_auth,
    },
)
async def my_payments(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
<<<<<<< HEAD
    # FIX #4: alias="status" olib tashlandi.
    status: Optional[PaymentStatus] = Query(
        None, description="Filter by payment status"
=======
    payment_status: Optional[PaymentStatus] = Query(
        None, alias="status", description="Filter by payment status"
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    ),
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
<<<<<<< HEAD
    return await service.get_payments(user.id, page, size, status)
=======
    return await service.get_payments(user.id, page, size, payment_status)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/payments/{payment_id}",
    response_model=PaymentOut,
    summary="Get a payment by ID",
    description="Returns a single payment record. Users can only access their own payments.",
    responses={
        200: {"description": "Payment returned successfully."},
        **_auth,
        **_404,
    },
)
async def get_payment(
    payment_id: uuid.UUID,
    user: User = Depends(get_current_user),
    service: BillingService = Depends(get_billing_service),
):
    payment = await service.get_payment_by_id(payment_id, user_id=user.id)
    if not payment:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Payment not found.")
    return payment


# ─────────────────────────────────────────────────────────────────────
# PAYMENTS — Admin
# ─────────────────────────────────────────────────────────────────────


<<<<<<< HEAD
@router.get(
    "/admin/payments",
    response_model=PaginatedPayments,
    summary="[Admin] List all payments",
    description="Returns a paginated list of all payments. **Requires admin role.**",
    dependencies=_admin_deps,
    responses={
        200: {"description": "Paginated payments returned successfully."},
        **_admin,
    },
)
async def get_all_payments(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Items per page"),
    # FIX #4: alias="status" olib tashlandi.
    status: Optional[PaymentStatus] = Query(
        None, description="Filter by payment status"
    ),
    service: BillingService = Depends(get_billing_service),
):
    return await service.get_all_payments(page, size, status)


@router.post(
    "/admin/payments",
=======
@router.post(
    "/admin/payments/manual",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
    summary="[Admin] Create a manual payment",
    description=(
        "Creates a payment record manually for a user (e.g. cash or offline transfer). "
        "**Requires admin role.**"
    ),
    dependencies=_admin_deps,
    responses={
        201: {"description": "Manual payment created successfully."},
        **_400,
        **_admin,
        **_422,
    },
)
async def manual_payment(
    data: ManualPaymentCreate,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.create_manual_payment(data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/admin/payments/{payment_id}/confirm",
    response_model=PaymentOut,
    summary="[Admin] Confirm a payment",
    description=(
        "Marks a pending payment as confirmed and activates the associated subscription. "
        "**Requires admin role.**"
    ),
    dependencies=_admin_deps,
    responses={
        200: {"description": "Payment confirmed and subscription activated."},
        **_400,
        **_admin,
        **_404,
    },
)
async def confirm_payment(
    payment_id: uuid.UUID,
    service: BillingService = Depends(get_billing_service),
):
    try:
        return await service.confirm_payment(payment_id)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(e))
