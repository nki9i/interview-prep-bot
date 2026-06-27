"""
Interview Prep Bot — Streamlit App
Generates personalized interview Q&A for any role + company.
"""
import os
import json
import streamlit as st
from openai import OpenAI
from datetime import date

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))

st.set_page_config(page_title="Interview Prep Bot", page_icon="🤖", layout="wide")
st.title("🤖 Interview Prep Bot")
st.caption("Enter a role + company → get a complete prep sheet with model answers")

SYSTEM_PROMPT = """You are an expert technical interviewer and career coach.
Generate a comprehensive interview prep sheet in JSON format.

Return:
{
  "role_overview": "2-3 sentence summary of what this role involves",
  "technical": [
    {"question": "...", "answer": "...", "difficulty": "easy|medium|hard"}
  ],
  "behavioral": [
    {"question": "...", "answer": "... (STAR format)", "competency": "..."}
  ],
  "company_specific": [
    {"question": "...", "answer": "...", "tip": "..."}
  ],
  "questions_to_ask": ["Question to ask interviewer 1", "Question 2", ...]
}

Include 7 technical, 7 behavioral, 4 company-specific, and 4 questions to ask.
Make answers specific, detailed, and 2-4 sentences long."""


def generate_prep(role: str, company: str, level: str, jd: str = "") -> dict:
    context = f"Role: {role}\nCompany: {company}\nExperience Level: {level}"
    if jd:
        context += f"\n\nJob Description:\n{jd[:2000]}"

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": context},
        ],
        temperature=0.7,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


def to_markdown(data: dict, role: str, company: str) -> str:
    md = f"# Interview Prep: {role} @ {company}\n*Generated {date.today()}*\n\n"
    md += f"## Role Overview\n{data['role_overview']}\n\n"

    md += "## Technical Questions\n"
    for i, q in enumerate(data["technical"], 1):
        md += f"### {i}. {q['question']} `{q['difficulty']}`\n**Answer:** {q['answer']}\n\n"

    md += "## Behavioral Questions\n"
    for i, q in enumerate(data["behavioral"], 1):
        md += f"### {i}. {q['question']}\n*Competency: {q['competency']}*\n**Answer:** {q['answer']}\n\n"

    md += "## Company-Specific Questions\n"
    for i, q in enumerate(data["company_specific"], 1):
        md += f"### {i}. {q['question']}\n**Answer:** {q['answer']}\n💡 *{q['tip']}*\n\n"

    md += "## Questions to Ask Them\n"
    for q in data["questions_to_ask"]:
        md += f"- {q}\n"
    return md


# ── UI ─────────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
role = col1.text_input("Role", placeholder="Data Scientist")
company = col2.text_input("Company", placeholder="Stripe")
level = col3.selectbox("Experience Level", ["Entry (0-2 yrs)", "Mid (2-5 yrs)", "Senior (5+ yrs)"])

jd = st.text_area("Job Description (optional — paste for more precise questions)", height=120)

if st.button("🚀 Generate Prep Sheet", type="primary", use_container_width=True):
    if not role or not company:
        st.error("Please enter a role and company.")
    elif not os.environ.get("OPENAI_API_KEY"):
        st.error("Set OPENAI_API_KEY environment variable.")
    else:
        with st.spinner(f"Generating prep sheet for {role} @ {company}..."):
            data = generate_prep(role, company, level, jd)
            st.session_state["prep_data"] = data
            st.session_state["prep_md"] = to_markdown(data, role, company)
            st.session_state["role"] = role
            st.session_state["company"] = company

if "prep_data" in st.session_state:
    data = st.session_state["prep_data"]

    st.divider()
    st.info(data["role_overview"])

    tab1, tab2, tab3, tab4 = st.tabs(["💻 Technical", "💬 Behavioral", "🏢 Company", "❓ Ask Them"])

    DIFFICULTY_BADGE = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}

    with tab1:
        for q in data["technical"]:
            badge = DIFFICULTY_BADGE.get(q.get("difficulty", "medium"), "🟡")
            with st.expander(f"{badge} {q['question']}"):
                st.markdown(q["answer"])

    with tab2:
        for q in data["behavioral"]:
            with st.expander(f"💬 {q['question']}"):
                st.caption(f"Competency: {q['competency']}")
                st.markdown(q["answer"])

    with tab3:
        for q in data["company_specific"]:
            with st.expander(f"🏢 {q['question']}"):
                st.markdown(q["answer"])
                st.info(f"💡 Tip: {q['tip']}")

    with tab4:
        for q in data["questions_to_ask"]:
            st.markdown(f"- {q}")

    st.divider()
    st.download_button(
        "⬇️ Download as Markdown",
        data=st.session_state["prep_md"],
        file_name=f"interview_prep_{st.session_state['role']}_{st.session_state['company']}.md".lower().replace(" ", "_"),
        mime="text/markdown",
    )
