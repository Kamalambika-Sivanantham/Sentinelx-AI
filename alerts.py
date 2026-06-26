from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.database.connection import get_db
from backend.models.models import Alert
from backend.schemas.schemas import AlertResponse, AlertUpdate
from backend.utils.logging_config import logger

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("", response_model=List[AlertResponse])
def read_alerts(db: Session = Depends(get_db)):
    """Fetch all system-wide alerts, ordered from most recent to oldest."""
    logger.info("Fetching security alerts.")
    return db.query(Alert).order_by(Alert.timestamp.desc()).all()

@router.put("/{id}", response_model=AlertResponse)
def update_alert_status(id: int, request: AlertUpdate, db: Session = Depends(get_db)):
    """Update the read status of an alert (e.g. Read, Unread)."""
    logger.info(f"Updating alert ID {id} status to '{request.status}'.")
    alert = db.query(Alert).filter(Alert.id == id).first()
    if not alert:
        # Fallback to search by alertId string (ALT-XXX)
        alert = db.query(Alert).filter(Alert.alertId == str(id)).first()
        if not alert:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Alert with ID {id} not found."
            )
            
    # Validate status input
    if request.status not in ["Read", "Unread"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be either 'Read' or 'Unread'."
        )

    alert.status = request.status
    db.commit()
    db.refresh(alert)
    return alert
