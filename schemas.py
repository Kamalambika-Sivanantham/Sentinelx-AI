from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime

# ==========================================
# Complaint Schemas
# ==========================================
class ComplaintBase(BaseModel):
    victimName: str = Field(..., min_length=2, max_length=100)
    phoneNumber: Optional[str] = None
    email: Optional[str] = None
    bankAccount: Optional[str] = None
    upiId: Optional[str] = None
    ipAddress: Optional[str] = None
    geoLocation: Optional[str] = None
    incidentDescription: str = Field(..., min_length=10)
    fraudType: str = Field(..., min_length=2)
    status: Optional[str] = "Pending"
    severity: Optional[str] = "Medium"

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintUpdate(BaseModel):
    victimName: Optional[str] = None
    phoneNumber: Optional[str] = None
    email: Optional[str] = None
    bankAccount: Optional[str] = None
    upiId: Optional[str] = None
    ipAddress: Optional[str] = None
    geoLocation: Optional[str] = None
    incidentDescription: Optional[str] = None
    fraudType: Optional[str] = None
    status: Optional[str] = None
    severity: Optional[str] = None

class ComplaintResponse(ComplaintBase):
    id: int
    complaintId: str
    createdAt: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# Alert Schemas
# ==========================================
class AlertResponse(BaseModel):
    id: int
    alertId: str
    title: str
    message: str
    severity: str
    timestamp: datetime
    status: str
    category: str

    model_config = ConfigDict(from_attributes=True)

class AlertUpdate(BaseModel):
    status: str  # e.g., "Read", "Unread"


# ==========================================
# AI Investigation Schemas
# ==========================================
class InvestigationAnalyzeRequest(BaseModel):
    incidentDescription: str
    complaintId: Optional[str] = None

class ExtractedEntities(BaseModel):
    phoneNumbers: List[str] = []
    emails: List[str] = []
    bankAccounts: List[str] = []
    upiIds: List[str] = []
    ipAddresses: List[str] = []
    geoLocations: List[str] = []

class InvestigationAnalyzeResponse(BaseModel):
    extractedEntities: ExtractedEntities
    aiSummary: str
    riskLevel: str
    recommendations: List[str]

class InvestigationSummaryResponse(BaseModel):
    totalAnalyzed: int
    criticalThreatsCount: int
    averageRiskScore: float
    topFraudTypes: List[Dict[str, Any]]


# ==========================================
# Criminal Network Schemas
# ==========================================
class NodeSchema(BaseModel):
    id: str
    label: str
    type: str
    riskScore: int

    model_config = ConfigDict(from_attributes=True)

class EdgeSchema(BaseModel):
    source: str
    target: str
    label: str

    model_config = ConfigDict(from_attributes=True)

class NetworkResponse(BaseModel):
    nodes: List[NodeSchema]
    edges: List[EdgeSchema]


# ==========================================
# Threat Correlation Schemas
# ==========================================
class CorrelatedItem(BaseModel):
    value: str
    complaintIds: List[str]
    count: int

class CorrelationResponse(BaseModel):
    phoneNumbers: List[CorrelatedItem]
    upiIds: List[CorrelatedItem]
    bankAccounts: List[CorrelatedItem]
    emails: List[CorrelatedItem]
    ipAddresses: List[CorrelatedItem]
    geoLocations: List[CorrelatedItem]


# ==========================================
# Reports Schemas
# ==========================================
class ReportCreate(BaseModel):
    title: str

class ReportResponse(BaseModel):
    id: int
    reportId: str
    title: str
    status: str
    createdAt: datetime
    downloadUrl: Optional[str] = None
    summary: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# Settings Schemas
# ==========================================
class SettingsResponse(BaseModel):
    riskThreshold: int
    enableNotifications: bool
    scanInterval: int
    apiKeys: Dict[str, str] = {}

    model_config = ConfigDict(from_attributes=True)

class SettingsUpdate(BaseModel):
    riskThreshold: Optional[int] = None
    enableNotifications: Optional[bool] = None
    scanInterval: Optional[int] = None
    apiKeys: Optional[Dict[str, str]] = None


# ==========================================
# Dashboard Schemas
# ==========================================
class DashboardActivityItem(BaseModel):
    type: str  # "complaint" or "alert"
    id: str    # complaintId or alertId
    title: str
    subtitle: str
    time: datetime
    severity: str

class DashboardResponse(BaseModel):
    totalComplaints: int
    activeInvestigations: int
    criminalNetworks: int
    riskScore: float
    recentActivity: List[DashboardActivityItem]
