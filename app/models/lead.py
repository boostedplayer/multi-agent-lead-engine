from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Lead(Base):
    __tablename__ = "leads"

    lead_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    email = Column(String(100))
    company_name = Column(String(100), nullable=False)
    website = Column(Text)
    industry = Column(String(100))
    status = Column(String(50), default="New")
    created_at = Column(DateTime, server_default=func.now())

    scores = relationship("LeadScore", back_populates="lead", lazy="select")
    emails = relationship("AIEmail", back_populates="lead", lazy="select")
    tasks = relationship("CRMTask", back_populates="lead", lazy="select")


class LeadScore(Base):
    __tablename__ = "lead_scores"

    score_id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.lead_id", ondelete="CASCADE"), nullable=False)
    score = Column(Integer)
    category = Column(String(50))
    reason = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    lead = relationship("Lead", back_populates="scores")


class AIEmail(Base):
    __tablename__ = "ai_emails"

    email_id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.lead_id", ondelete="CASCADE"), nullable=False)
    subject = Column(Text)
    body = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    lead = relationship("Lead", back_populates="emails")


class CRMTask(Base):
    __tablename__ = "crm_tasks"

    task_id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.lead_id", ondelete="CASCADE"), nullable=False)
    task_description = Column(Text)
    due_date = Column(Date)
    status = Column(String(50), default="Pending")

    lead = relationship("Lead", back_populates="tasks")
