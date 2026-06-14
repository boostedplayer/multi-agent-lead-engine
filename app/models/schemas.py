from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


class LeadCreate(BaseModel):
    name: str
    email: str
    company_name: str
    website: Optional[str] = None
    industry: Optional[str] = None


class LeadResponse(BaseModel):
    lead_id: int
    name: Optional[str]
    email: Optional[str]
    company_name: str
    website: Optional[str]
    industry: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class LeadScoreResponse(BaseModel):
    score_id: int
    lead_id: int
    score: int
    category: str
    reason: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AIEmailResponse(BaseModel):
    email_id: int
    lead_id: int
    subject: str
    body: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ProcessLeadResponse(BaseModel):
    lead_id: int
    company_name: str
    research_summary: str
    pain_points: List[str]
    lead_score: int
    lead_category: str
    scoring_reason: str
    email_subject: Optional[str] = None
    email_body: Optional[str] = None
    crm_updated: bool
    final_response: str
