from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class HCP(Base):
    __tablename__ = "hcps"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255))
    hospital = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, nullable=False, default=1)
    hcp_name = Column(String(255), nullable=False)
    rep_name = Column(String(255))
    interaction_date = Column(String(50))
    interaction_type = Column(String(100), default="Visit")
    drug_discussed = Column(String(255))
    notes = Column(Text)
    summary = Column(Text)
    sentiment = Column(String(50), default="neutral")
    follow_up_date = Column(String(50))
    follow_up_notes = Column(Text)
    outcome = Column(String(255))
    source = Column(String(50), default="form")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class FollowUp(Base):
    __tablename__ = "followups"
    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, nullable=False)
    hcp_name = Column(String(255))
    follow_up_date = Column(String(50))
    notes = Column(Text)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
