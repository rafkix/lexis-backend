# app/modules/users/router.py
<<<<<<< HEAD
from fastapi import APIRouter, Depends, File, UploadFile
=======
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
<<<<<<< HEAD
from app.modules.auth.service import AuthService
from app.modules.users.schemas import (
    ApiResponse,
    ChangePasswordRequest,
    DeleteAccountRequest,
    DeviceResponse,
    PhoneUpdateRequestSchema,
    PhoneUpdateVerifySchema,
    ReferralSummary,
    RevokeOtherDevicesRequest,
    SetPasswordRequest,
    UpdateAvatarUrlRequest,
    UpdateProfileRequest,
    UserResponse,
)
from app.modules.users.service import UserService
=======
from app.modules.users.service import UserService
from app.modules.users.schemas import (
    ApiResponse,
    ChangePasswordSchema,
    DeleteAccountSchema,
    DeviceResponse,
    PhoneUpdateRequestSchema,
    PhoneUpdateVerifySchema,
    RevokeOthersSchema,
    SetPasswordSchema,
    UpdateUserSchema,
    UpdateAvatarSchema,
    UserResponse,
)

# ─── Shared response doc blocks ───────────────────────────────────────────────

_400 = {400: {"description": "Bad request — invalid input or business rule violation."}}
_401 = {401: {"description": "Not authenticated — Bearer token missing or invalid."}}
_404 = {404: {"description": "Not found — resource does not exist."}}
_422 = {422: {"description": "Validation error — request body is malformed."}}

_base = {**_401, **_422}

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

router = APIRouter(
    prefix="/users",
    tags=["Users"],
<<<<<<< HEAD
    dependencies=[Depends(get_current_user)],  # all routes require authentication
)

# Shared response doc blocks
_400 = {400: {"description": "Bad request."}}
_401 = {401: {"description": "Not authenticated."}}
_404 = {404: {"description": "Not found."}}
_409 = {409: {"description": "Conflict — resource already exists."}}
_422 = {422: {"description": "Validation error."}}
_429 = {429: {"description": "Too many requests."}}


def _svc(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)


def _auth_svc(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


# =============================================================================
# Profile
# =============================================================================
=======
    dependencies=[Depends(get_current_user)],  # auth required for ALL endpoints
)


def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)


# ══════════════════════════════════════════════════════════════════════
# PROFILE
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/me",
    response_model=ApiResponse[UserResponse],
    summary="Get current user profile",
<<<<<<< HEAD
    responses={200: {"description": "Profile returned."}, **_401},
)
async def get_me(
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    return ApiResponse(data=await svc.get_profile(user))


@router.get(
    "/me/referral",
    response_model=ApiResponse[ReferralSummary],
    summary="Get my referral code and invite stats",
    responses={200: {"description": "Referral summary returned."}, **_401},
)
async def get_referral_summary(
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    return ApiResponse(data=await svc.get_referral_summary(user))
=======
    description="Returns the authenticated user's full profile information.",
    responses={
        200: {"description": "Profile returned successfully."},
        **_401,
    },
)
async def get_me(
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    return ApiResponse(data=service._serialize_user(user))
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.put(
    "/me",
    response_model=ApiResponse[UserResponse],
    summary="Update profile",
<<<<<<< HEAD
    description="Update display name, username, or metadata. Only provided fields are changed.",
    responses={200: {"description": "Profile updated."}, **_400, **_401, **_409},
)
async def update_profile(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    result = await svc.update_profile(user, payload)
=======
    description="Updates the authenticated user's display name, username, or metadata. Only provided fields are changed.",
    responses={
        200: {"description": "Profile updated successfully."},
        **_400,
        **_base,
    },
)
async def update_profile(
    data: UpdateUserSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.update_profile(user, data)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(data=result["user"], message=result["message"])


@router.delete(
    "/me",
    response_model=ApiResponse[None],
    summary="Delete account",
<<<<<<< HEAD
    description="Permanently deletes the account. Password confirmation is required. **Irreversible.**",
    responses={200: {"description": "Account deleted."}, **_400, **_401},
)
async def delete_account(
    payload: DeleteAccountRequest,
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    result = await svc.delete_account(user, payload.password)
    return ApiResponse(message=result["message"])


# =============================================================================
# Avatar
# =============================================================================
=======
    description=(
        "Permanently deletes the authenticated user's account. "
        "Password confirmation is required. **This action is irreversible.**"
    ),
    responses={
        200: {"description": "Account deleted successfully."},
        **_400,
        **_base,
    },
)
async def delete_account(
    data: DeleteAccountSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.delete_account(user, data.password)
    return ApiResponse(message=result["message"])


# ══════════════════════════════════════════════════════════════════════
# AVATAR
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.patch(
    "/me/avatar/upload",
    response_model=ApiResponse[dict],
<<<<<<< HEAD
    summary="Upload a new avatar image",
    description="Accepted formats: JPEG, PNG, WebP. Maximum size: 2 MB.",
    responses={200: {"description": "Avatar updated."}, **_400, **_401},
=======
    summary="Upload avatar image",
    description=(
        "Uploads a new avatar for the authenticated user. "
        "Accepted formats: JPEG, PNG, WebP. Maximum file size: **2 MB**."
    ),
    responses={
        200: {"description": "Avatar uploaded and updated successfully."},
        **_400,
        **_base,
    },
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
async def upload_avatar(
    avatar: UploadFile = File(
        ..., description="Image file (JPEG / PNG / WebP, max 2 MB)"
    ),
    user: User = Depends(get_current_user),
<<<<<<< HEAD
    svc: UserService = Depends(_svc),
):
    result = await svc.upload_avatar(user, avatar)
=======
    service: UserService = Depends(get_user_service),
):
    result = await service.update_avatar(user, avatar)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(data={"avatar": result["avatar"]}, message=result["message"])


@router.patch(
    "/me/avatar/url",
    response_model=ApiResponse[dict],
<<<<<<< HEAD
    summary="Set avatar via HTTPS URL",
    description="Points the user's avatar to an external HTTPS URL instead of an uploaded file.",
    responses={200: {"description": "Avatar URL updated."}, **_400, **_401},
)
async def set_avatar_url(
    payload: UpdateAvatarUrlRequest,
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    result = await svc.set_avatar_url(user, payload.avatar_url)
    return ApiResponse(data={"avatar": result["avatar"]}, message=result["message"])


# =============================================================================
# Password  (authenticated flows — delegates to AuthService)
# =============================================================================
=======
    summary="Set avatar via CDN URL",
    description="Sets the authenticated user's avatar to an external CDN URL instead of an uploaded file.",
    responses={
        200: {"description": "Avatar URL updated successfully."},
        **_400,
        **_base,
    },
)
async def update_avatar_url(
    data: UpdateAvatarSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.confirm_avatar_url(user, data.avatar_url)
    return ApiResponse(data={"avatar": result["avatar"]}, message=result["message"])


# ══════════════════════════════════════════════════════════════════════
# PASSWORD
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.post(
    "/me/password/set",
    response_model=ApiResponse[None],
<<<<<<< HEAD
    summary="Set a password for social-login accounts",
    description="For users who signed up via Google or Telegram and have no password yet.",
    responses={200: {"description": "Password set."}, **_400, **_401},
)
async def set_password(
    payload: SetPasswordRequest,
    user: User = Depends(get_current_user),
    svc: AuthService = Depends(_auth_svc),
):
    result = await svc.set_password(user, payload.new_password)
=======
    summary="Set password (social users)",
    description=(
        "Allows users who signed up via social login (Google, Apple, etc.) "
        "to set a password for the first time, enabling email/password login."
    ),
    responses={
        200: {"description": "Password set successfully."},
        **_400,
        **_base,
    },
)
async def set_password(
    data: SetPasswordSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.set_password(user, data.new_password)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(message=result["message"])


@router.post(
    "/me/password/change",
    response_model=ApiResponse[None],
<<<<<<< HEAD
    summary="Change the current password",
    description="Requires the existing password for confirmation. All other sessions will be revoked.",
    responses={200: {"description": "Password changed."}, **_400, **_401},
)
async def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    svc: AuthService = Depends(_auth_svc),
):
    result = await svc.change_password(
        user=user,
        current_password=payload.current_password,
        new_password=payload.new_password,
=======
    summary="Change password",
    description="Changes the authenticated user's password. Requires the current password for confirmation.",
    responses={
        200: {"description": "Password changed successfully."},
        **_400,
        **_base,
    },
)
async def change_password(
    data: ChangePasswordSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.change_password(
        user=user,
        current_password=data.current_password,
        new_password=data.new_password,
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    )
    return ApiResponse(message=result["message"])


<<<<<<< HEAD
# =============================================================================
# Devices / sessions  (delegates to AuthService)
# =============================================================================
=======
# ══════════════════════════════════════════════════════════════════════
# DEVICES / SESSIONS
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.get(
    "/me/devices",
    response_model=ApiResponse[list[DeviceResponse]],
<<<<<<< HEAD
    summary="List active sessions",
    responses={200: {"description": "Active sessions returned."}, **_401},
)
async def list_devices(
    user: User = Depends(get_current_user),
    svc: AuthService = Depends(_auth_svc),
):
    devices = await svc.get_sessions(user, active_only=True)
=======
    summary="List active devices",
    description="Returns all active sessions (devices) for the authenticated user.",
    responses={
        200: {"description": "Active device list returned successfully."},
        **_401,
    },
)
async def get_devices(
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    devices = await service.get_devices(user)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(data=devices)


@router.delete(
    "/me/devices/{session_id}",
    response_model=ApiResponse[None],
<<<<<<< HEAD
    summary="Revoke a specific session",
    responses={200: {"description": "Session revoked."}, **_401, **_404},
=======
    summary="Revoke a device session",
    description="Logs out a specific device by its session ID. The device will need to re-authenticate.",
    responses={
        200: {"description": "Device session revoked successfully."},
        **_401,
        **_404,
    },
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
)
async def revoke_device(
    session_id: str,
    user: User = Depends(get_current_user),
<<<<<<< HEAD
    svc: AuthService = Depends(_auth_svc),
):
    result = await svc.revoke_session(user, session_id)
=======
    service: UserService = Depends(get_user_service),
):
    result = await service.revoke_device(user, session_id)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(message=result["message"])


@router.delete(
    "/me/devices",
    response_model=ApiResponse[None],
<<<<<<< HEAD
    summary="Revoke all other sessions",
    description="Keeps the current session active and revokes everything else.",
    responses={200: {"description": "Other sessions revoked."}, **_400, **_401},
)
async def revoke_other_devices(
    payload: RevokeOtherDevicesRequest,
    user: User = Depends(get_current_user),
    svc: AuthService = Depends(_auth_svc),
):
    result = await svc.revoke_other_sessions(user, payload.current_session_id)
    return ApiResponse(message=result["message"])


# =============================================================================
# Phone update  (two-step flow)
# =============================================================================
=======
    summary="Revoke all other device sessions",
    description=(
        "Logs out all devices except the current one. "
        "Pass the `current_session_id` in the request body to identify which session to keep."
    ),
    responses={
        200: {"description": "All other device sessions revoked successfully."},
        **_400,
        **_base,
    },
)
async def revoke_other_devices(
    data: RevokeOthersSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.revoke_other_devices(user, data.current_session_id)
    return ApiResponse(message=result["message"])


# ══════════════════════════════════════════════════════════════════════
# PHONE NUMBER
# ══════════════════════════════════════════════════════════════════════
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@router.post(
    "/me/phone/request",
    response_model=ApiResponse[dict],
<<<<<<< HEAD
    summary="Request phone number change — step 1",
    description="Sends a 6-digit OTP to the user's email address.",
    responses={200: {"description": "OTP sent."}, **_400, **_401, **_409, **_429},
)
async def request_phone_update(
    payload: PhoneUpdateRequestSchema,
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    result = await svc.request_phone_update(user, payload.phone)
=======
    summary="Request phone number change (step 1)",
    description=(
        "Sends a 6-digit SMS verification code to the new phone number. "
        "Call `/me/phone/verify` next to confirm the code and apply the change."
    ),
    responses={
        200: {"description": "SMS verification code sent successfully."},
        **_400,
        **_base,
    },
)
async def request_phone_update(
    data: PhoneUpdateRequestSchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.request_phone_update(user, data.phone)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(
        data={"expires_in": result.get("expires_in")},
        message=result["message"],
    )


@router.post(
    "/me/phone/verify",
    response_model=ApiResponse[dict],
<<<<<<< HEAD
    summary="Confirm phone number change — step 2",
    description="Validates the OTP from step 1 and updates the phone number.",
    responses={200: {"description": "Phone updated."}, **_400, **_401, **_429},
)
async def verify_phone_update(
    payload: PhoneUpdateVerifySchema,
    user: User = Depends(get_current_user),
    svc: UserService = Depends(_svc),
):
    result = await svc.verify_phone_update(user, payload.phone, payload.code)
=======
    summary="Verify phone number change (step 2)",
    description=(
        "Confirms the SMS code received in step 1 and updates the user's phone number. "
        "The code expires after a short period — request a new one if it has expired."
    ),
    responses={
        200: {"description": "Phone number verified and updated successfully."},
        **_400,
        **_base,
    },
)
async def verify_phone_update(
    data: PhoneUpdateVerifySchema,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    result = await service.verify_phone_update(user, data.phone, data.code)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    return ApiResponse(data={"phone": result.get("phone")}, message=result["message"])
