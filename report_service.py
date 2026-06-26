import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from backend.models.models import Report, Complaint, Alert, NetworkNode
from typing import Dict, Any

def generate_system_report(db: Session, title: str) -> Report:
    """
    Compiles system statistics and generates a security report.
    Saves the report details in the SQLite database and returns the model instance.
    """
    total_complaints = db.query(Complaint).count()
    active_cases = db.query(Complaint).filter(Complaint.status == "Investigating").count()
    total_alerts = db.query(Alert).count()
    total_nodes = db.query(NetworkNode).count()
    
    # Query fraud types distribution
    fraud_distribution = {}
    complaints = db.query(Complaint.fraudType).all()
    for (f_type,) in complaints:
        fraud_distribution[f_type] = fraud_distribution.get(f_type, 0) + 1

    fraud_summary_lines = []
    for f_type, count in sorted(fraud_distribution.items(), key=lambda x: x[1], reverse=True):
        fraud_summary_lines.append(f"- {f_type}: {count} cases")
    fraud_summary_str = "\n".join(fraud_summary_lines) if fraud_summary_lines else "- No cases logged"

    # Assemble report markdown/text summary
    report_id = f"REP-{uuid.uuid4().hex[:8].upper()}"
    summary = f"""### SENTINELX AI SECURE REPORT - {report_id}
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Title: {title}

#### 1. Executive Telemetry
- Total Complaints Logged: {total_complaints}
- Active Investigations: {active_cases}
- System Threat Alerts Triggered: {total_alerts}
- Criminal Network Nodes Analyzed: {total_nodes}

#### 2. Fraud Vectors Breakdown
{fraud_summary_str}

#### 3. Investigation Insights
This document compiles threat metrics across multiple channels. Indicators of compromise (IOCs) such as suspect IP addresses, bank accounts, and UPI aliases have been correlated to isolate distinct cybercrime operations.

Recommended action: Refer high-priority incidents directly to regional cyber police cells and notify respective financial institutions for asset freezing.
"""

    db_report = Report(
        reportId=report_id,
        title=title,
        status="Completed",
        downloadUrl=f"/reports/{report_id}/download",
        summary=summary
    )
    
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report
