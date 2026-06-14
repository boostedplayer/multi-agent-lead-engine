from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel
from app.graph.state import CRMState
from app.utils.llm import get_llm


class EmailOutput(BaseModel):
    subject: str
    email_body: str


async def email_node(state: CRMState) -> dict:
    llm = get_llm(temperature=0.7)
    structured_llm = llm.with_structured_output(EmailOutput)

    category = state.get("lead_category", "Warm")
    tone = "urgent and direct" if category == "Hot" else "warm and conversational"
    contact = state.get("lead_name") or "there"
    pain_points = ", ".join(state.get("pain_points") or []) or "operational efficiency"

    result: EmailOutput = await structured_llm.ainvoke([
        SystemMessage(content=(
            f"You are a B2B sales email specialist. Write personalized outreach emails that are: "
            f"concise (under 150 words), value-focused (reference their specific pain points), "
            f"tone: {tone}. No generic templates. End with a soft, low-pressure call to action."
        )),
        HumanMessage(content=(
            f"Write a personalized outreach email for:\n"
            f"Contact: {contact}\n"
            f"Company: {state['company_name']}\n"
            f"Industry: {state.get('industry') or 'Unknown'}\n"
            f"Lead Score: {state.get('lead_score')}/100 ({category} Lead)\n"
            f"Summary: {state.get('research_summary') or 'Not available'}\n"
            f"Pain Points: {pain_points}\n\n"
            f"Return a compelling subject line and email body."
        )),
    ])

    return {
        "email_subject": result.subject,
        "email_body": result.email_body,
    }
