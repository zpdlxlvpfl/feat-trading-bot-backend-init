from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/users", tags=["user-profile-settings"])


@router.post(
    "/{user_id}/settings",
    response_model=schemas.UserProfileSettingsResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user_settings(
    user_id: str,
    settings: schemas.UserProfileSettingsUpdate,
    db: Session = Depends(get_db),
):
    existing = (
        db.query(models.UserProfileSettings)
        .filter(models.UserProfileSettings.user_id == user_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Settings for user '{user_id}' already exist.",
        )
    db_settings = models.UserProfileSettings(
        user_id=user_id, **settings.model_dump()
    )
    db.add(db_settings)
    db.commit()
    db.refresh(db_settings)
    return db_settings


@router.get(
    "/{user_id}/settings",
    response_model=schemas.UserProfileSettingsResponse,
)
def get_user_settings(user_id: str, db: Session = Depends(get_db)):
    db_settings = (
        db.query(models.UserProfileSettings)
        .filter(models.UserProfileSettings.user_id == user_id)
        .first()
    )
    if not db_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Settings for user '{user_id}' not found.",
        )
    return db_settings


@router.put(
    "/{user_id}/settings",
    response_model=schemas.UserProfileSettingsResponse,
)
def update_user_settings(
    user_id: str,
    settings: schemas.UserProfileSettingsUpdate,
    db: Session = Depends(get_db),
):
    db_settings = (
        db.query(models.UserProfileSettings)
        .filter(models.UserProfileSettings.user_id == user_id)
        .first()
    )
    if not db_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Settings for user '{user_id}' not found.",
        )
    for field, value in settings.model_dump(exclude_unset=True).items():
        setattr(db_settings, field, value)
    db.commit()
    db.refresh(db_settings)
    return db_settings


@router.delete(
    "/{user_id}/settings",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user_settings(user_id: str, db: Session = Depends(get_db)):
    db_settings = (
        db.query(models.UserProfileSettings)
        .filter(models.UserProfileSettings.user_id == user_id)
        .first()
    )
    if not db_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Settings for user '{user_id}' not found.",
        )
    db.delete(db_settings)
    db.commit()
