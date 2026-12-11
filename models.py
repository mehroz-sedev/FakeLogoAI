from sqlalchemy import Boolean
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text,
    Float
)
import sqlalchemy.orm

from .database import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    is_admin = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime(timezone=True), default=utc_now)

    detections = sqlalchemy.orm.relationship(
        "DetectionHistory",
        back_populates="user"
    )


class ReferenceLogo(Base):
    __tablename__ = "reference_logos"

    id = Column(Integer, primary_key=True, index=True)
    brand_name = Column(String(150), nullable=False, index=True)
    category = Column(String(100), nullable=True)
    image_path = Column(String(500), nullable=False)
    image_hash = Column(String(64), nullable=True, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)


class DetectionHistory(Base):
    __tablename__ = "detection_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    uploaded_image_path = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)

    similarity_score = Column(Float, nullable=True)
    result_status = Column(String(50), default="pending")
    matched_brand = Column(String(150), nullable=True)
    report = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utc_now)

    user = sqlalchemy.orm.relationship(
        "User",
        back_populates="detections"
    )
