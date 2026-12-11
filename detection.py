
import io
import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, ReferenceLogo, DetectionHistory
from .auth import get_current_user
from ..services.logo_similarity import compare_images


router = APIRouter(
    prefix="/detect",
    tags=["Logo Detection"]
)

BACKEND_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BACKEND_DIR / "uploads" / "detections"
REFERENCE_DIR = BACKEND_DIR / "uploads"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 8 * 1024 * 1024

ALLOWED_FORMATS = {"PNG", "JPEG", "WEBP"}


@router.post("/")
async def detect_logo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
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
                    detail="Image must be at least 16x16 pixels."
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
            detail="Invalid image file."
        )

    except HTTPException:
        raise

    filename = f"{uuid.uuid4().hex}.png"
    file_path = UPLOAD_DIR / filename

    # Store the uploaded image.
    file_path.write_bytes(contents)

    references = db.query(ReferenceLogo).all()

    if not references:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=404,
            detail="No reference logos are available for comparison."
        )

    matches = []

    try:
        for reference in references:

            reference_path = REFERENCE_DIR / reference.image_path

            if not reference_path.is_file():
                continue

            scores = compare_images(
                contents,
                reference_path
            )

            matches.append({
                "reference_id": reference.id,
                "brand_name": reference.brand_name,
                "category": reference.category,
                "image_url": f"/uploads/{reference.image_path}",
                **scores
            })

        matches.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Logo comparison failed. Check reference images and server logs."
        )

    top_matches = matches[:5]

    best_match = top_matches[0] if top_matches else None

    # These are screening labels, not counterfeit classifications.
    if best_match and best_match["similarity_score"] >= 85:
        result_status = "high_similarity"
    elif best_match and best_match["similarity_score"] >= 65:
        result_status = "possible_similarity"
    else:
        result_status = "no_strong_match"

    history = DetectionHistory(
        user_id=current_user.id,
        uploaded_image_path=f"detections/{filename}",
        file_name=file.filename or "uploaded_logo",
        similarity_score=(
            best_match["similarity_score"]
            if best_match else None
        ),
        result_status=result_status,
        matched_brand=(
            best_match["brand_name"]
            if best_match else None
        ),
        report="Heuristic visual similarity screening. "
               "Not a counterfeit determination."
    )

    try:
        db.add(history)
        db.commit()
        db.refresh(history)
    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Could not save detection result."
        )

    return {
        "detection_id": history.id,
        "file_name": history.file_name,
        "result_status": result_status,
        "comparison_method": "Perceptual hash + ORB",
        "best_match": best_match,
        "matches": top_matches,
        "total_references_checked": len(references),
        "successful_comparisons": len(matches),
        "disclaimer": (
            "Similarity scores are heuristic visual comparisons, "
            "not probabilities or proof of counterfeit status."
        )
    }
