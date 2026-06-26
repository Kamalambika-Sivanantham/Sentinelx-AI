from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, List

from backend.database.connection import get_db
from backend.models.models import NetworkNode, NetworkEdge
from backend.schemas.schemas import NetworkResponse, NodeSchema, EdgeSchema
from backend.utils.logging_config import logger

router = APIRouter(prefix="/network", tags=["Criminal Network"])

@router.get("", response_model=NetworkResponse)
def get_criminal_network(db: Session = Depends(get_db)):
    """
    Returns nodes and edges representing flagged entities and their associations.
    Used to render force-directed relationship graphs.
    """
    logger.info("Fetching criminal network graph structure.")
    
    nodes = db.query(NetworkNode).all()
    edges = db.query(NetworkEdge).all()

    # Map database entries to schema-compliant response objects
    nodes_response = [
        NodeSchema(
            id=node.id,
            label=node.label,
            type=node.type,
            riskScore=node.riskScore
        ) for node in nodes
    ]

    edges_response = [
        EdgeSchema(
            source=edge.source,
            target=edge.target,
            label=edge.label
        ) for edge in edges
    ]

    return NetworkResponse(nodes=nodes_response, edges=edges_response)
