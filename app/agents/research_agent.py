from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel
from typing import List
from app.graph.state import CRMState
from app.utils.llm import get_llm


class ResearchOutput(BaseModel):
    company_summary: str
    industry: str
    pain_points: List[str]
    recent_activity: str


async def research_node(state: CRMState) -> dict:
    llm = get_llm(temperature=0.3)
    structured_llm = llm.with_structured_output(ResearchOutput)

    result: ResearchOutput = await structured_llm.ainvoke([
        SystemMessage(content=(
            "You are a B2B sales research analyst. Given a company name and industry, "
            "produce a concise business intelligence summary focused on: what they do, "
            "their key operational pain points, recent market activity, and how AI "
            "workflow automation could address their needs. Be specific and business-focused."
        )),
        HumanMessage(content=(
            f"Research this lead:\n"
            f"Company: {state['company_name']}\n"
            f"Website: {state.get('website') or 'Unknown'}\n"
            f"Industry: {state.get('industry') or 'Unknown'}\n\n"
            f"Return: company_summary, industry, 3-5 pain_points, recent_activity."
        )),
    ])

    return {
        "research_summary": result.company_summary,
        "industry": result.industry,
        "pain_points": result.pain_points,
    }
