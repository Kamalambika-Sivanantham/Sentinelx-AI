from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any

from backend.database.connection import get_db
from backend.models.models import Complaint
from backend.schemas.schemas import InvestigationAnalyzeRequest, InvestigationAnalyzeResponse, InvestigationSummaryResponse
from backend.services.ai_service import analyze_text
from backend.utils.logging_config import logger

router = APIRouter(prefix="/investigation", tags=["AI Investigation"])

@router.post("/analyze", response_model=InvestigationAnalyzeResponse)
def analyze_complaint_text(request: InvestigationAnalyzeRequest):
    """
    Directly runs the NLP AI parser against raw description text.
    Extracts identifiers, compiles a dynamic risk evaluation, and recommends security countermeasures.
    """
    logger.info("AI Analysis requested for incident text.")
    analysis_results = analyze_text(request.incidentDescription)
    return analysis_results

@router.get("/summary", response_model=InvestigationSummaryResponse)
def get_investigation_summary(db: Session = Depends(get_db)):
    """
    Returns high-level statistics based on AI-processed database records.
    Maps severities (Low, Medium, High, Critical) to numeric scores to yield an average threat level.
    """
    logger.info("Aggregating investigation summary telemetry.")
    
    total_complaints = db.query(Complaint).count()
    if total_complaints == 0:
        return {
            "totalAnalyzed": 0,
            "criticalThreatsCount": 0,
            "averageRiskScore": 0.0,
            "topFraudTypes": []
        }

    # Count Critical complaints
    critical_count = db.query(Complaint).filter(Complaint.severity == "Critical").count()

    # Calculate average risk score
    # Low: 25, Medium: 50, High: 75, Critical: 100
    complaints = db.query(Complaint.severity).all()
    score_map = {"Low": 25, "Medium": 50, "High": 75, "Critical": 100}
    total_score = sum(score_map.get(c[0], 50) for c in complaints)
    avg_score = float(total_score) / total_complaints

    # Top fraud types sorted by case count
    fraud_counts = (
        db.query(Complaint.fraudType, func.count(Complaint.id).label("count"))
        .group_by(Complaint.fraudType)
        .order_by(func.count(Complaint.id).desc())
        .limit(5)
        .all()
    )
    
    top_frauds = [{"name": row[0], "value": row[1]} for row in fraud_counts]

    return {
        "totalAnalyzed": total_complaints,
        "criticalThreatsCount": critical_count,
        "averageRiskScore": round(avg_score, 1),
        "topFraudTypes": top_frauds
    }
