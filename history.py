
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DetectionHistory
from app.routes.auth import get_current_user

router = APIRouter(prefix="/history", tags=["Detection History"])

# history.py is inside backend/app/routes/
BACKEND_DIR = Path(__file__).resolve().parents[2]
UPLOADS_DIR = (BACKEND_DIR / "uploads").resolve()


def get_owned_detection(
    db: Session,
    detection_id: int,
    user_id: int
):
    detection = (
        db.query(DetectionHistory)
        .filter(
            DetectionHistory.id == detection_id,
            DetectionHistory.user_id == user_id
        )
        .first()
    )

    if detection is None:
        # Do not reveal whether another user's record exists.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Detection record not found."
        )

    return detection


def build_image_url(image_path: str | None):
    if not image_path:
        return None

    # Stored paths should look like: detections/example.png
    safe_path = Path(image_path)

    if safe_path.is_absolute() or ".." in safe_path.parts:
        return None

    return "/uploads/" + "/".join(safe_path.parts)


def serialize_detection(detection: DetectionHistory):
    return {
        "id": detection.id,
        "file_name": detection.file_name,
        "image_url": build_image_url(detection.uploaded_image_path),
        "similarity_score": detection.similarity_score,
        "result_status": detection.result_status,
        "matched_brand": detection.matched_brand,
        "report": detection.report,
        "created_at": (
            detection.created_at.isoformat()
            if detection.created_at else None
        )
    }


def delete_uploaded_file(image_path: str | None):
    """Delete only files inside backend/uploads."""
    if not image_path:
        return

    relative_path = Path(image_path)

    if relative_path.is_absolute() or ".." in relative_path.parts:
        return

    file_path = (UPLOADS_DIR / relative_path).resolve()

    try:
        file_path.relative_to(UPLOADS_DIR)
    except ValueError:
        return

    if file_path.is_file():
        file_path.unlink(missing_ok=True)


@router.get("/")
def list_detection_history(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    records = (
        db.query(DetectionHistory)
        .filter(DetectionHistory.user_id == current_user.id)
        .order_by(DetectionHistory.created_at.desc())
        .all()
    )

    return {
        "total": len(records),
        "items": [serialize_detection(record) for record in records]
    }


@router.get("/{detection_id}")
def get_detection_report(
    detection_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    detection = get_owned_detection(
        db,
        detection_id,
        current_user.id
    )

    return serialize_detection(detection)


@router.delete("/{detection_id}")
def delete_detection_record(
    detection_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    detection = get_owned_detection(
        db,
        detection_id,
        current_user.id
    )

    image_path = detection.uploaded_image_path

    db.delete(detection)
    db.commit()

    delete_uploaded_file(image_path)

    return {
        "message": "Detection record deleted successfully.",
        "deleted_id": detection_id
    }


@router.delete("/")
def clear_detection_history(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    records = (
        db.query(DetectionHistory)
        .filter(DetectionHistory.user_id == current_user.id)
        .all()
    )

    image_paths = [record.uploaded_image_path for record in records]
    deleted_count = len(records)

    for record in records:
        db.delete(record)

    db.commit()

    for image_path in image_paths:
        delete_uploaded_file(image_path)

    return {
        "message": "Your detection history has been cleared.",
        "deleted_count": deleted_count
    }
