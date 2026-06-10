# app/modules/ielts_listening/audio_upload.py
#
# Dedicated endpoint for uploading audio files.
# Bu router asosiy router bilan birga app/main.py da ro'yxatdan o'tkaziladi:
#
#   from app.modules.ielts_listening.router import router as listening_router
#   from app.modules.ielts_listening.audio_upload import audio_router
#   app.include_router(listening_router)
#   app.include_router(audio_router)

from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.modules.auth.dependencies import require_roles

# Import the required libraries for S3 / local storage:
# import boto3  yoki  from app.core.storage import upload_to_s3

audio_router = APIRouter(prefix="/ielts/listening/admin", tags=["IELTS Listening — Audio"])

# Local storage path (development only). Use S3 in production.
# Storage configuration — override with environment variables in production
_UPLOAD_DIR = os.environ.get("AUDIO_UPLOAD_DIR", "static/audio")
_BASE_URL = os.environ.get("AUDIO_BASE_URL", "/static/audio")
_MAX_AUDIO_BYTES = int(os.environ.get("MAX_AUDIO_UPLOAD_BYTES", str(200 * 1024 * 1024)))
_CHUNK_SIZE = 1024 * 1024


class AudioUploadResponse(BaseModel):
    test_id:   str
    audio_url: str
    filename:  str
    size_bytes: int


@audio_router.post(
    "/upload/audio",
    response_model=AudioUploadResponse,
    summary="[ADMIN] Upload audio file for a listening test",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("ADMIN"))],
)
async def upload_audio(
    test_id:    str        = Form(..., description="Test ID (8 char)"),
    audio_file: UploadFile = File(..., description="MP3 yoki M4A audio fayl"),
    db:         AsyncSession = Depends(get_db),
):
    """
    Audio faylni serverga yuklaydi va `listening_tests.audio_url` ni yangilaydi.

    **Qo'llab-quvvatlanadigan formatlar:** mp3, m4a, ogg, wav
    **Maksimal hajm:** 200 MB (server konfiguratsiyasida sozlanadi)

    Production'da bu endpoint faylni to'g'ridan-to'g'ri AWS S3 yoki
    boshqa object storage'ga yuklaydi va public URL ni qaytaradi.
    """
    # Validate file format
    allowed_ext = {".mp3", ".m4a", ".ogg", ".wav"}
    original_name = audio_file.filename or "audio"
    ext = os.path.splitext(original_name)[-1].lower()
    if ext not in allowed_ext:
        raise HTTPException(
            400,
            f"Unsupported audio format '{ext}'. Allowed: {', '.join(allowed_ext)}",
        )

    # Test mavjudligini tekshirish
    from app.modules.ielts_listening.models import ListeningTest
    res = await db.execute(select(ListeningTest).where(ListeningTest.id == test_id))
    test = res.scalar_one_or_none()
    if not test:
        raise HTTPException(404, f"Test '{test_id}' not found")

    # Fayl nomi (unique)
    unique_name = f"{test_id}_{uuid.uuid4().hex}{ext}"

    # ── Development: lokal saqlash ──────────────────────────────────
    os.makedirs(_UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(_UPLOAD_DIR, unique_name)
    size_bytes = 0
    try:
        with open(file_path, "wb") as f:
            while chunk := await audio_file.read(_CHUNK_SIZE):
                size_bytes += len(chunk)
                if size_bytes > _MAX_AUDIO_BYTES:
                    raise HTTPException(413, "Audio file exceeds the size limit")
                f.write(chunk)
    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise

    if size_bytes == 0:
        raise HTTPException(400, "Uploaded audio file is empty")

    audio_url = f"{_BASE_URL}/{unique_name}"

    # ── Production: S3 ga yuklash (izoh) ───────────────────────────
    # s3_client = boto3.client("s3")
    # s3_client.put_object(
    #     Bucket=settings.S3_BUCKET,
    #     Key=f"ielts/listening/audio/{unique_name}",
    #     Body=content,
    #     ContentType=f"audio/{ext.lstrip('.')}",
    #     ACL="public-read",
    # )
    # audio_url = f"https://{settings.S3_BUCKET}.s3.amazonaws.com/ielts/listening/audio/{unique_name}"

    # Test'ni yangilash
    test.audio_url = audio_url
    await db.commit()

    return AudioUploadResponse(
        test_id=test_id,
        audio_url=audio_url,
        filename=unique_name,
        size_bytes=size_bytes,
    )
