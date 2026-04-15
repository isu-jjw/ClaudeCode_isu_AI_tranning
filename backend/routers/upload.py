import os
import uuid
import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from services.ocr_service import parse_receipt

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
UPLOADS_DIR = Path(__file__).parent.parent / "uploads"


@router.post("/upload")
async def upload_receipt(file: UploadFile = File(...)):
    # 파일 형식 검증
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"지원하지 않는 파일 형식입니다. JPG, PNG, PDF만 업로드 가능합니다. (받은 형식: {file.content_type})",
        )

    # 파일 크기 검증
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="파일 크기가 10MB를 초과합니다.",
        )

    # 파일 저장
    UPLOADS_DIR.mkdir(exist_ok=True)
    ext = Path(file.filename).suffix
    save_name = f"{uuid.uuid4()}{ext}"
    save_path = UPLOADS_DIR / save_name

    with open(save_path, "wb") as f:
        f.write(contents)

    # OCR 파싱
    try:
        expense = await parse_receipt(contents, file.content_type, str(save_path))
    except Exception as e:
        save_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"OCR 파싱 중 오류가 발생했습니다: {str(e)}")

    return expense
