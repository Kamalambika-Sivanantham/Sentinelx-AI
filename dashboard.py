from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from backend.database.connection import get_db
from backend.models.models import Complaint, Alert, NetworkNode
from backend.schemas.schemas import DashboardResponse, DashboardActivityItem
from backend.utils.logging_config import logger

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("", response_model=DashboardResponse)
def get_dashboard_data(db: Session = Depends(get_db)):
    """
    Retrieves system telemetry statistics for the Dashboard view.
    Aggregates complaints, counts network vertices, and compiles recent safety incidents.
    """
    logger.info("Retrieving dashboard statistics.")
    
    # 1. Counts
    total_complaints = db.query(Complaint).count()
    active_investigations = db.query(Complaint).filter(Complaint.status == "Investigating").count()
    criminal_networks = db.query(NetworkNode).count() # Returns count of seeded entities

    # 2. Risk Score calculation (weighted average)
    if total_complaints > 0:
        score_map = {"Low": 25, "Medium": 50, "High": 75, "Critical": 100}
        all_severities = db.query(Complaint.severity).all()
        total_score = sum(score_map.get(row[0], 50) for row in all_severities)
        avg_risk_score = float(total_score) / total_complaints
    else:
        avg_risk_score = 0.0

    # 3. Compile Recent Activity (combining recent complaints and alerts)
    recent_complaints = db.query(Complaint).order_by(Complaint.createdAt.desc()).limit(5).all()
    recent_alerts = db.query(Alert).order_by(Alert.timestamp.desc()).limit(5).all()

    activity_items: List[DashboardActivityItem] = []

    # Map complaints to activity timeline items
    for comp in recent_complaints:
        activity_items.append(
            DashboardActivityItem(
                type="complaint",
                id=comp.complaintId,
                title=comp.victimName,
                subtitle=f"Reported {comp.fraudType} Fraud",
                time=comp.createdAt,
                severity=comp.severity
            )
        )

    # Map alerts to activity timeline items
    for alert in recent_alerts:
        activity_items.append(
            DashboardActivityItem(
                type="alert",
                id=alert.alertId,
                title=alert.title,
                subtitle=alert.message,
                time=alert.timestamp,
                severity=alert.severity
            )
        )

    # Sort all activity items descending by time, limit to 5
    activity_items.sort(key=lambda x: x.time, reverse=True)
    recent_activity = activity_items[:5]

    return DashboardResponse(
        totalComplaints=total_complaints,
        activeInvestigations=active_investigations,
        criminalNetworks=criminal_networks,
        riskScore=round(avg_risk_score, 1),
        recentActivity=recent_activity
    )
