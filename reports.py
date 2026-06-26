from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from backend.database.connection import get_db
from backend.models.models import Report
from backend.schemas.schemas import ReportCreate, ReportResponse
from backend.services.report_service import generate_system_report
from backend.utils.logging_config import logger

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("", response_model=List[ReportResponse])
def read_reports(db: Session = Depends(get_db)):
    """Fetch all reports logged in the system database."""
    logger.info("Fetching list of all generated reports.")
    return db.query(Report).order_by(Report.createdAt.desc()).all()

@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def generate_report(request: ReportCreate, db: Session = Depends(get_db)):
    """
    Compiles database threat metrics and saves a structured summary report.
    Returns the metadata of the compiled report.
    """
    logger.info(f"Triggering generation of security report: '{request.title}'")
    try:
        report = generate_system_report(db, request.title)
        return report
    except Exception as e:
        logger.error(f"Error compiling report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate report due to internal error: {str(e)}"
        )
