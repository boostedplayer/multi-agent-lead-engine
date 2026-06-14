from typing import TypedDict, Optional, List


class CRMState(TypedDict):
    lead_id: int
    company_name: str
    lead_name: Optional[str]
    lead_email: Optional[str]
    website: Optional[str]
    industry: Optional[str]

    # Research Agent ne ye fill kiya
    research_summary: Optional[str]
    pain_points: List[str]

    # Lead Scoring Agent ne ye fill kiya
    lead_score: Optional[int]
    lead_category: Optional[str]   # Hot | Warm | Cold — lead ki category
    scoring_reason: Optional[str]

    # Email Agent ne fill kiya — sirf Hot/Warm leads ke liye
    email_subject: Optional[str]
    email_body: Optional[str]

    # CRM Update Agent ne fill kiya
    crm_updated: bool
    final_response: Optional[str]
