from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.models import Complaint
from typing import Dict, List, Any

def get_correlations(db: Session) -> Dict[str, List[Dict[str, Any]]]:
    """
    Scans the database to find shared indicators across different complaints.
    Returns lists of correlated items where a value appears in 2 or more complaints.
    """
    categories = {
        "phoneNumbers": Complaint.phoneNumber,
        "upiIds": Complaint.upiId,
        "bankAccounts": Complaint.bankAccount,
        "emails": Complaint.email,
        "ipAddresses": Complaint.ipAddress,
        "geoLocations": Complaint.geoLocation
    }
    
    correlation_results = {
        "phoneNumbers": [],
        "upiIds": [],
        "bankAccounts": [],
        "emails": [],
        "ipAddresses": [],
        "geoLocations": []
    }

    for key, model_field in categories.items():
        # Query to find duplicate values (count > 1) that are not empty/null
        query = (
            db.query(model_field, func.count(Complaint.id).label("match_count"))
            .filter(model_field.isnot(None))
            .filter(model_field != "")
            .group_by(model_field)
            .having(func.count(Complaint.id) > 1)
            .all()
        )

        for value, count in query:
            # Skip common generic entries or placeholders
            if not value or str(value).lower() in ["none", "null", "n/a", "unknown"]:
                continue
                
            # Fetch the actual complaintIds that share this value
            complaints = (
                db.query(Complaint.complaintId)
                .filter(model_field == value)
                .all()
            )
            complaint_ids = [c[0] for c in complaints]

            correlation_results[key].append({
                "value": value,
                "complaintIds": complaint_ids,
                "count": count
            })

        # Sort each list by count descending
        correlation_results[key].sort(key=lambda x: x["count"], reverse=True)

    return correlation_results
