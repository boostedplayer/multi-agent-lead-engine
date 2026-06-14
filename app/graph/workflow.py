from langgraph.graph import StateGraph, START, END
from app.graph.state import CRMState
from app.agents.research_agent import research_node
from app.agents.scoring_agent import scoring_node
from app.agents.email_agent import email_node
from app.agents.crm_update_agent import crm_update_node


def _route(state: CRMState) -> str:
    """Hot/Warm leads ko email agent ke paas bhejo; Cold leads seedha CRM update pe jaate hain."""
    return "email" if state.get("lead_category") in ("Hot", "Warm") else "crm_update"


def build_workflow():
    builder = StateGraph(CRMState)

    builder.add_node("research", research_node)
    builder.add_node("scoring", scoring_node)
    builder.add_node("email", email_node)
    builder.add_node("crm_update", crm_update_node)

    builder.add_edge(START, "research")
    builder.add_edge("research", "scoring")
    builder.add_conditional_edges(
        "scoring",
        _route,
        {"email": "email", "crm_update": "crm_update"},
    )
    builder.add_edge("email", "crm_update")
    builder.add_edge("crm_update", END)

    return builder.compile()


crm_workflow = build_workflow()
