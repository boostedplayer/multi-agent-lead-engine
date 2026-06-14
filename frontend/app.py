import os
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

st.set_page_config(page_title="Multi-Agent CRM", layout="wide")

st.markdown(
    """
    <style>
    .status-hot  { color: #ef4444; font-weight: 600; }
    .status-warm { color: #f59e0b; font-weight: 600; }
    .status-cold { color: #3b82f6; font-weight: 600; }
    .status-new  { color: #6b7280; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Multi-Agent CRM")

STATUS_ICON = {
    "Hot Lead":  "🔴",
    "Warm Lead": "🟡",
    "Cold Lead":  "🔵",
    "New":        "⚪",
}

tab_leads, tab_add = st.tabs(["Leads", "Add Lead"])

# ── Leads wala section ───────────────────────────────────────────────────────
with tab_leads:
    header_col, refresh_col = st.columns([9, 1])
    header_col.subheader("All Leads")
    if refresh_col.button("↺ Refresh"):
        st.rerun()

    try:
        resp = requests.get(f"{API_BASE}/crm/leads", timeout=5)
        resp.raise_for_status()
        leads = resp.json()
    except Exception as exc:
        st.error(f"Cannot reach API at {API_BASE}. Is it running?  ({exc})")
        leads = []

    if not leads:
        st.info("No leads yet — add one in the **Add Lead** tab.")

    for lead in leads:
        lid = lead["lead_id"]
        icon = STATUS_ICON.get(lead["status"], "⚪")

        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns([3, 2, 2, 2, 2])
            c1.markdown(f"**{lead['company_name']}**  \n`#{lid}`")
            c2.write(lead.get("name") or "—")
            c3.write(lead.get("industry") or "—")
            c4.write(f"{icon} {lead['status']}")

            if c5.button("⚡ Process with AI", key=f"proc_{lid}"):
                with st.spinner(f"Running AI agents for **{lead['company_name']}** …"):
                    try:
                        r = requests.post(
                            f"{API_BASE}/crm/process-lead/{lid}", timeout=120
                        )
                        r.raise_for_status()
                        st.session_state[f"result_{lid}"] = r.json()
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Processing failed: {exc}")

            result = st.session_state.get(f"result_{lid}")
            if result:
                with st.expander("AI Results", expanded=True):
                    score    = result.get("lead_score", 0)
                    category = result.get("lead_category", "—")
                    updated  = result.get("crm_updated", False)

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Lead Score", f"{score} / 100")
                    m2.metric("Category", category)
                    m3.metric("CRM Updated", "Yes ✅" if updated else "No")

                    st.markdown("**Research Summary**")
                    st.write(result.get("research_summary") or "—")

                    pain_points = result.get("pain_points") or []
                    if pain_points:
                        st.markdown("**Pain Points**")
                        for pt in pain_points:
                            st.write(f"• {pt}")

                    st.markdown("**Scoring Reason**")
                    st.write(result.get("scoring_reason") or "—")

                    if result.get("email_subject"):
                        st.markdown("**Generated Outreach Email**")
                        st.info(
                            f"**Subject:** {result['email_subject']}\n\n"
                            f"{result.get('email_body', '')}"
                        )

# ── Lead add karne wala section ───────────────────────────────────────────────
with tab_add:
    st.subheader("Add New Lead")

    with st.form("add_lead"):
        col_l, col_r = st.columns(2)
        name         = col_l.text_input("Contact Name")
        email        = col_r.text_input("Email")
        company_name = col_l.text_input("Company Name *")
        website      = col_r.text_input("Website")
        industry     = st.text_input("Industry")

        submitted = st.form_submit_button("Add Lead", type="primary")

    if submitted:
        if not company_name.strip():
            st.error("Company name is required.")
        else:
            payload = {
                "name":         name.strip() or None,
                "email":        email.strip() or None,
                "company_name": company_name.strip(),
                "website":      website.strip() or None,
                "industry":     industry.strip() or None,
            }
            try:
                r = requests.post(f"{API_BASE}/crm/leads", json=payload, timeout=5)
                r.raise_for_status()
                st.success(
                    f"Lead **{company_name}** added! "
                    "Switch to the **Leads** tab and click ⚡ Process with AI."
                )
            except Exception as exc:
                st.error(f"Failed to add lead: {exc}")
