from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field
from app.graph.state import CRMState
from app.utils.llm import get_llm


class ScoringOutput(BaseModel):
    lead_score: int = Field(ge=0, le=100, description="Score from 0 to 100")
    category: Literal["Hot", "Warm", "Cold"]
    reason: str = Field(description="One to two sentence explanation of the score")


async def scoring_node(state: CRMState) -> dict:
    llm = get_llm(temperature=0.1)
    structured_llm = llm.with_structured_output(ScoringOutput)

    pain_points = ", ".join(state.get("pain_points") or []) or "None identified"

    result: ScoringOutput = await structured_llm.ainvoke([
        SystemMessage(content=(
            "You are a B2B lead scoring specialist for an AI automation company. "
            "Score leads 0–100 based on: industry fit for AI automation, pain point alignment, "
            "company maturity, and budget potential. "
            "Categories — Hot: 70–100 (engage immediately), Warm: 40–69 (nurture), Cold: 0–39 (low priority)."
        )),
        HumanMessage(content=(
            f"Score this lead:\n"
            f"Company: {state['company_name']}\n"
            f"Industry: {state.get('industry') or 'Unknown'}\n"
            f"Summary: {state.get('research_summary') or 'Not available'}\n"
            f"Pain Points: {pain_points}\n\n"
            f"Return lead_score (0-100), category (Hot/Warm/Cold), and reason."
        )),
    ])

    return {
        "lead_score": result.lead_score,
        "lead_category": result.category,
        "scoring_reason": result.reason,
    }
