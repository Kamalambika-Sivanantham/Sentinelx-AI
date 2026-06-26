from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database.connection import Base

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaintId = Column(String, unique=True, index=True, nullable=False)
    victimName = Column(String, nullable=False)
    phoneNumber = Column(String, index=True, nullable=True)
    email = Column(String, index=True, nullable=True)
    bankAccount = Column(String, index=True, nullable=True)
    upiId = Column(String, index=True, nullable=True)
    ipAddress = Column(String, index=True, nullable=True)
    geoLocation = Column(String, nullable=True)
    incidentDescription = Column(Text, nullable=False)
    fraudType = Column(String, nullable=False)
    status = Column(String, default="Pending")       # e.g., Pending, Investigating, Resolved
    severity = Column(String, default="Medium")      # e.g., Low, Medium, High, Critical
    createdAt = Column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alertId = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String, default="Medium")      # e.g., Low, Medium, High, Critical
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, default="Unread")        # e.g., Unread, Read
    category = Column(String, nullable=False)        # e.g., Correlation, Network, Critical


class NetworkNode(Base):
    __tablename__ = "network_nodes"

    # Using node identifier like "phone_+919988776655" or "ip_103.24.5.12" as primary key
    id = Column(String, primary_key=True, index=True)
    label = Column(String, nullable=False)
    type = Column(String, nullable=False)            # e.g., suspect, victim, phone, upi, bank_account, ip, email
    riskScore = Column(Integer, default=0)


class NetworkEdge(Base):
    __tablename__ = "network_edges"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, ForeignKey("network_nodes.id", ondelete="CASCADE"), nullable=False)
    target = Column(String, ForeignKey("network_nodes.id", ondelete="CASCADE"), nullable=False)
    label = Column(String, nullable=False)            # e.g., linked_to, used_by, reported_in


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reportId = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    status = Column(String, default="Completed")      # Completed, Pending, Failed
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    downloadUrl = Column(String, nullable=True)
    summary = Column(Text, nullable=True)


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, default=1)
    apiKeys = Column(Text, nullable=True)             # JSON string representing API key configurations
    riskThreshold = Column(Integer, default=75)
    enableNotifications = Column(Boolean, default=True)
    scanInterval = Column(Integer, default=60)        # in seconds
