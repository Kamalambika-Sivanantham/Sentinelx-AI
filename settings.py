from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from backend.database.connection import get_db
from backend.models.models import Settings
from backend.schemas.schemas import SettingsResponse, SettingsUpdate
from backend.utils.logging_config import logger

router = APIRouter(prefix="/settings", tags=["Settings"])

def get_or_create_settings(db: Session) -> Settings:
    """Helper to retrieve the single settings row, or initialize default config if missing."""
    settings = db.query(Settings).filter(Settings.id == 1).first()
    if not settings:
        default_keys = {
            "openai": "sk-proj-****************",
            "virus_total": "vt-key-**********"
        }
        settings = Settings(
            id=1,
            apiKeys=json.dumps(default_keys),
            riskThreshold=75,
            enableNotifications=True,
            scanInterval=60
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.get("", response_model=SettingsResponse)
def read_settings(db: Session = Depends(get_db)):
    """Fetch current system configuration."""
    logger.info("Fetching application settings.")
    settings = get_or_create_settings(db)
    
    # Parse apiKeys string to dict
    try:
        keys_dict = json.loads(settings.apiKeys) if settings.apiKeys else {}
    except Exception:
        keys_dict = {}

    return SettingsResponse(
        riskThreshold=settings.riskThreshold,
        enableNotifications=settings.enableNotifications,
        scanInterval=settings.scanInterval,
        apiKeys=keys_dict
    )

@router.put("", response_model=SettingsResponse)
def update_settings(request: SettingsUpdate, db: Session = Depends(get_db)):
    """Update system configurations like notification status, threat scan time limits, and keys."""
    logger.info("Updating application settings.")
    settings = get_or_create_settings(db)

    # Apply changes if provided in body
    if request.riskThreshold is not None:
        settings.riskThreshold = request.riskThreshold
    if request.enableNotifications is not None:
        settings.enableNotifications = request.enableNotifications
    if request.scanInterval is not None:
        settings.scanInterval = request.scanInterval
    if request.apiKeys is not None:
        # Merge keys with existing or overwrite
        try:
            existing_keys = json.loads(settings.apiKeys) if settings.apiKeys else {}
        except Exception:
            existing_keys = {}
        existing_keys.update(request.apiKeys)
        settings.apiKeys = json.dumps(existing_keys)

    db.commit()
    db.refresh(settings)

    # Return updated object
    try:
        keys_dict = json.loads(settings.apiKeys) if settings.apiKeys else {}
    except Exception:
        keys_dict = {}

    return SettingsResponse(
        riskThreshold=settings.riskThreshold,
        enableNotifications=settings.enableNotifications,
        scanInterval=settings.scanInterval,
        apiKeys=keys_dict
    )
