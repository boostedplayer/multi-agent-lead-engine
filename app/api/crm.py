import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.lead import Lead, LeadScore, AIEmail
from app.models.schemas import (
    LeadCreate,
    LeadResponse,
    LeadScoreResponse,
    AIEmailResponse,
    ProcessLeadResponse,
)
from app.graph.workflow import crm_workflow
from app.utils.redis_cache import get_cached, set_cached

router = APIRouter(prefix="/crm", tags=["CRM"])


@router.get("/leads", response_model=List[LeadResponse])
async def list_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Lead).offset(skip).limit(limit))
    return result.scalars().all()


@router.post("/leads", response_model=LeadResponse, status_code=201)
async def create_lead(data: LeadCreate, db: AsyncSession = Depends(get_db)):
    lead = Lead(**data.model_dump())
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return lead


@router.get("/leads/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lead).where(Lead.lead_id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.post("/process-lead/{lead_id}", response_model=ProcessLeadResponse)
async def process_lead(lead_id: int, db: AsyncSession = Depends(get_db)):
    cache_key = f"crm:processed:{lead_id}"
    cached = await get_cached(cache_key)
    if cached:
        return json.loads(cached)

    result = await db.execute(select(Lead).where(Lead.lead_id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    initial_state = {
        "lead_id": lead.lead_id,
        "company_name": lead.company_name,
        "lead_name": lead.name,
        "lead_email": lead.email,
        "website": lead.website,
        "industry": lead.industry,
        "research_summary": None,
        "pain_points": [],
        "lead_score": None,
        "lead_category": None,
        "scoring_reason": None,
        "email_subject": None,
        "email_body": None,
        "crm_updated": False,
        "final_response": None,
    }

    final_state = await crm_workflow.ainvoke(initial_state)

    response = ProcessLeadResponse(
        lead_id=final_state["lead_id"],
        company_name=final_state["company_name"],
        research_summary=final_state.get("research_summary") or "",
        pain_points=final_state.get("pain_points") or [],
        lead_score=final_state.get("lead_score") or 0,
        lead_category=final_state.get("lead_category") or "",
        scoring_reason=final_state.get("scoring_reason") or "",
        email_subject=final_state.get("email_subject"),
        email_body=final_state.get("email_body"),
        crm_updated=final_state.get("crm_updated", False),
        final_response=final_state.get("final_response") or "",
    )

    await set_cached(cache_key, response.model_dump_json())
    return response


@router.get("/leads/{lead_id}/score", response_model=LeadScoreResponse)
async def get_score(lead_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LeadScore)
        .where(LeadScore.lead_id == lead_id)
        .order_by(LeadScore.created_at.desc())
        .limit(1)
    )
    score = result.scalar_one_or_none()
    if not score:
        raise HTTPException(status_code=404, detail="No score found for this lead")
    return score


@router.get("/leads/{lead_id}/email", response_model=AIEmailResponse)
async def get_email(lead_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AIEmail)
        .where(AIEmail.lead_id == lead_id)
        .order_by(AIEmail.created_at.desc())
        .limit(1)
    )
    email = result.scalar_one_or_none()
    if not email:
        raise HTTPException(status_code=404, detail="No email found for this lead")
    return email
