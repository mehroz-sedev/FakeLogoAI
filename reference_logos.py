
import hashlib
import io
import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status
)
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ReferenceLogo, User
from .auth import get_current_user, get_admin_user


router = APIRouter(
    prefix="/reference-logos",
    tags=["Reference Logos"]
)

BACKEND_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BACKEND_DIR / "uploads" / "reference"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 8 * 1024 * 1024

ALLOWED_FORMATS = {
    "PNG": ".png",
    "JPEG": ".jpg",
    "WEBP": ".webp"
}


@router.post("/", status_code=status.HTTP_201_CREATED)
async def add_reference_logo(
    brand_name: str = Form(..., min_length=2, max_length=150),
    category: str = Form("", max_length=100),
    description: str = Form("", max_length=1000),
    file: UploadFile = File(...),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    brand_name = brand_name.strip()

    if len(brand_name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid brand name."
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if not contents or len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Image must be between 1 byte and 8 MB."
        )

    try:
        with Image.open(io.BytesIO(contents)) as image:
            image_format = image.format

            if image_format not in ALLOWED_FORMATS:
                raise HTTPException(
                    status_code=400,
                    detail="Only PNG, JPEG and WEBP images are accepted."
                )

            if image.width < 16 or image.height < 16:
                raise HTTPException(
                    status_code=400,
                    detail="Image dimensions must be at least 16x16."
                )

            if image.width > 6000 or image.height > 6000:
                raise HTTPException(
                    status_code=400,
                    detail="Image dimensions cannot exceed 6000x6000."
                )

            image.verify()

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported image."
        )

    except HTTPException:
        raise

    image_hash = hashlib.sha256(contents).hexdigest()

    existing = db.query(ReferenceLogo).filter(
        ReferenceLogo.image_hash == image_hash
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This exact image already exists in the database."
        )

    extension = ALLOWED_FORMATS[image_format]
    filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(contents)

    logo = ReferenceLogo(
        brand_name=brand_name,
        category=category.strip() or None,
        image_path=f"reference/{filename}",
        image_hash=image_hash,
        description=description.strip() or None
    )

    try:
        db.add(logo)
        db.commit()
        db.refresh(logo)

    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise

    return {
        "message": "Reference logo added successfully.",
        "id": logo.id,
        "brand_name": logo.brand_name,
        "category": logo.category,
        "image_url": f"/uploads/{logo.image_path}"
    }


@router.get("/")
def list_reference_logos(
    q: str = Query("", max_length=150),
    category: str = Query("", max_length=100),
    skip: int = Query(0, ge=0),
    limit: int = Query(30, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ReferenceLogo)

    if q.strip():
        query = query.filter(
            ReferenceLogo.brand_name.ilike(f"%{q.strip()}%")
        )

    if category.strip():
        query = query.filter(
            ReferenceLogo.category.ilike(f"%{category.strip()}%")
        )

    total = query.count()

    logos = (
        query.order_by(ReferenceLogo.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "items": [
            {
                "id": logo.id,
                "brand_name": logo.brand_name,
                "category": logo.category,
                "description": logo.description,
                "image_url": f"/uploads/{logo.image_path}",
                "created_at": logo.created_at
            }
            for logo in logos
        ]
    }


@router.delete("/{logo_id}")
def delete_reference_logo(
    logo_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    logo = db.query(ReferenceLogo).filter(
        ReferenceLogo.id == logo_id
    ).first()

    if not logo:
        raise HTTPException(
            status_code=404,
            detail="Reference logo not found."
        )

    file_path = BACKEND_DIR / "uploads" / logo.image_path

    db.delete(logo)
    db.commit()

    file_path.unlink(missing_ok=True)

    return {
        "message": "Reference logo deleted successfully.",
        "id": logo_id
    }
