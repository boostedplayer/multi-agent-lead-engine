from datetime import date, timedelta
from sqlalchemy import update
from app.database import AsyncSessionLocal
from app.models.lead import Lead, LeadScore, AIEmail, CRMTask
from app.graph.state import CRMState

_STATUS_MAP = {"Hot": "Hot Lead", "Warm": "Warm Lead", "Cold": "Cold Lead"}
_FOLLOW_UP_DAYS = {"Hot": 3, "Warm": 7, "Cold": 30}


async def crm_update_node(state: CRMState) -> dict:
    lead_id = state["lead_id"]
    category = state.get("lead_category") or "Cold"
    days = _FOLLOW_UP_DAYS.get(category, 14)

    async with AsyncSessionLocal() as db:
        await db.execute(
            update(Lead)
            .where(Lead.lead_id == lead_id)
            .values(status=_STATUS_MAP.get(category, "Contacted"))
        )

        if state.get("lead_score") is not None:
            db.add(LeadScore(
                lead_id=lead_id,
                score=state["lead_score"],
                category=category,
                reason=state.get("scoring_reason") or "",
            ))

        if state.get("email_subject"):
            db.add(AIEmail(
                lead_id=lead_id,
                subject=state["email_subject"],
                body=state.get("email_body") or "",
            ))

        db.add(CRMTask(
            lead_id=lead_id,
            task_description=f"Follow up with {state['company_name']} ({category} Lead)",
            due_date=date.today() + timedelta(days=days),
            status="Pending",
        ))

        await db.commit()

    return {
        "crm_updated": True,
        "final_response": (
            f"Lead processed. Score: {state.get('lead_score')}/100 ({category}). "
            f"Follow-up task created — due in {days} days."
        ),
    }
