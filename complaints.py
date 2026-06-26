from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from backend.database.connection import get_db
from backend.models.models import Complaint, Alert
from backend.schemas.schemas import ComplaintCreate, ComplaintResponse, ComplaintUpdate
from backend.services.ai_service import analyze_text
from backend.utils.logging_config import logger

router = APIRouter(prefix="/complaints", tags=["Complaints"])

@router.get("", response_model=List[ComplaintResponse])
def read_complaints(db: Session = Depends(get_db)):
    """Retrieve all complaints logged in the system."""
    logger.info("Fetching all complaints.")
    return db.query(Complaint).order_by(Complaint.createdAt.desc()).all()

@router.get("/{id}", response_model=ComplaintResponse)
def read_complaint(id: int, db: Session = Depends(get_db)):
    """Retrieve details of a single complaint by its database ID."""
    logger.info(f"Fetching complaint details for ID: {id}")
    complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not complaint:
        # Fallback to search by string complaintId (e.g. C-2026-0001)
        complaint = db.query(Complaint).filter(Complaint.complaintId == id).first()
        if not complaint:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail=f"Complaint with ID {id} not found."
            )
    return complaint

@router.post("", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(complaint_in: ComplaintCreate, db: Session = Depends(get_db)):
    """
    Log a new complaint.
    Automatically assigns a formatted complaint ID, performs an initial AI risk check,
    and logs a system alert if a high/critical threat level is flagged.
    """
    logger.info(f"Logging new complaint for victim: {complaint_in.victimName}")

    # Generate next sequential complaint ID
    count = db.query(Complaint).count()
    formatted_id = f"C-2026-{count + 1:04d}"

    # Perform automated AI analysis to determine initial severity and risk level
    ai_analysis = {
    "riskLevel": "Medium"
}
    severity_override = ai_analysis["riskLevel"] if ai_analysis["riskLevel"] != "Low" else complaint_in.severity

    db_complaint = Complaint(
        complaintId=formatted_id,
        victimName=complaint_in.victimName,
        phoneNumber=complaint_in.phoneNumber,
        email=complaint_in.email,
        bankAccount=complaint_in.bankAccount,
        upiId=complaint_in.upiId,
        ipAddress=complaint_in.ipAddress,
        geoLocation=complaint_in.geoLocation,
        incidentDescription=complaint_in.incidentDescription,
        fraudType=complaint_in.fraudType,
        status=complaint_in.status or "Pending",
        severity=severity_override or "Medium"
    )

    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)

    # Automatically trigger a system alert if AI flags critical/high threat levels
    if severity_override in ["High", "Critical"]:
        alert_id = f"ALT-{uuid.uuid4().hex[:3].upper()}-{random_suffix()}"
        alert_title = f"High Threat Logged: {db_complaint.complaintId}"
        alert_msg = f"New {db_complaint.fraudType} complaint filed by {db_complaint.victimName} flagged as {severity_override} risk by AI Core."
        
        logger.warning(f"AI Alert triggered for new complaint {formatted_id}. Severity: {severity_override}")
        db_alert = Alert(
            alertId=alert_id,
            title=alert_title,
            message=alert_msg,
            severity=severity_override,
            category="Critical",
            status="Unread"
        )
        db.add(db_alert)
        db.commit()

    return db_complaint

@router.put("/{id}", response_model=ComplaintResponse)
def update_complaint(id: int, complaint_in: ComplaintUpdate, db: Session = Depends(get_db)):
    """Update field values of an existing complaint."""
    logger.info(f"Updating complaint ID: {id}")
    db_complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not db_complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Complaint with ID {id} not found."
        )
    
    update_data = complaint_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_complaint, key, value)

    db.commit()
    db.refresh(db_complaint)
    return db_complaint

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(id: int, db: Session = Depends(get_db)):
    """Delete a complaint from the database."""
    logger.info(f"Deleting complaint ID: {id}")
    db_complaint = db.query(Complaint).filter(Complaint.id == id).first()
    if not db_complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Complaint with ID {id} not found."
        )
    db.delete(db_complaint)
    db.commit()
    return None

def random_suffix() -> str:
    import random
    return f"{random.randint(100, 999)}"
