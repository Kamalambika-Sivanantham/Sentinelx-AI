from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.schemas.schemas import CorrelationResponse
from backend.services.correlation_service import get_correlations
from backend.utils.logging_config import logger

router = APIRouter(prefix="/correlation", tags=["Threat Correlation"])

@router.get("", response_model=CorrelationResponse)
def get_threat_correlation(db: Session = Depends(get_db)):
    """
    Scans logged complaints to trace recurrent IOC identifiers.
    Returns overlapping phone numbers, bank accounts, UPIs, emails, IPs, and locations.
    """
    logger.info("Threat intelligence correlation check requested.")
    correlations = get_correlations(db)
    return correlations
