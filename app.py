import streamlit as st
from google import genai
import json

st.set_page_config(page_title="Résumé Scorer", layout="wide")

page_style = """
<style>
body, .stApp {
    min-height: 100vh;
    background: radial-gradient(circle at top left, rgba(236, 72, 153, 0.28), transparent 24%),
                radial-gradient(circle at bottom right, rgba(59, 130, 246, 0.24), transparent 24%),
                linear-gradient(180deg, #050816 0%, #101827 42%, #0f172a 100%);
    color: #f8fafc;
}
.main {
    background-color: rgba(15, 23, 42, 0.90);
    backdrop-filter: blur(20px);
    border-radius: 36px;
    padding: 32px;
    box-shadow: 0 36px 96px rgba(15, 23, 42, 0.85);
}
.stButton>button {
    background: linear-gradient(135deg, #ec4899 0%, #8b5cf6 100%);
    color: white;
    border-radius: 18px;
    padding: 14px 30px;
    font-weight: 700;
    box-shadow: 0 18px 48px rgba(236, 72, 153, 0.32);
}
.stButton>button:hover {
    background: linear-gradient(135deg, #db2777 0%, #7c3aed 100%);
}
.stFileUploader, .stFileUploader>div {
    background: rgba(15, 23, 42, 0.92);
    border: 1px solid rgba(124, 58, 237, 0.35);
    border-radius: 22px;
    padding: 20px;
    box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.05), 0 22px 60px rgba(15, 23, 42, 0.35);
}
.stFileUploader label, .stFileUploader button, .stFileUploader span, .stFileUploader p {
    color: #f8fafc !important;
}
.stFileUploader button {
    background: linear-gradient(135deg, #fb7185 0%, #8b5cf6 100%);
    border: none;
    border-radius: 16px;
    padding: 14px 24px;
    box-shadow: 0 12px 30px rgba(139, 92, 246, 0.24);
}
.stFileUploader button:hover {
    background: linear-gradient(135deg, #f43f5e 0%, #7c3aed 100%);
}
.stTextArea>div>textarea, .stTextInput>div>input {
    border-radius: 22px;
    border: 1px solid rgba(124, 58, 237, 0.4);
    box-shadow: inset 0 12px 36px rgba(15, 23, 42, 0.28);
    background: rgba(15, 23, 42, 0.96);
    color: #f8fafc;
}
.stTextArea>div>textarea::placeholder, .stTextInput>div>input::placeholder {
    color: rgba(248, 250, 252, 0.6);
}
.stTextArea>div>textarea:focus, .stTextInput>div>input:focus {
    border-color: #a855f7;
    box-shadow: inset 0 14px 36px rgba(124, 58, 237, 0.22);
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
    color: #f8fafc;
}
.css-1d391kg, .css-1outpf7, .css-1offfwp {padding: 0 !important;}
</style>
"""

st.markdown(page_style, unsafe_allow_html=True)

st.markdown(
    """
    <div style='border-radius: 28px; padding: 32px; background: linear-gradient(135deg, #7c3aed 0%, #ec4899 45%, #f59e0b 100%); color: white; margin-bottom: 28px; box-shadow: 0 20px 45px rgba(124, 58, 237, 0.35);'>
        <h1 style='margin: 0; font-size: 2.6rem;'>Résumé vs JD Fit Scorer</h1>
        <p style='margin: 12px 0 0 0; font-size: 1.05rem; opacity: 0.94; max-width: 780px;'>Upload or paste your résumé and job description, then use Gemini to score the match, surface gaps, and get learning recommendations.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "<div style='margin-bottom: 26px; padding: 24px; border-radius: 22px; background: rgba(15, 23, 42, 0.88); border: 1px solid rgba(124, 58, 237, 0.28); box-shadow: 0 18px 35px rgba(67, 56, 202, 0.22);'>"
    "<h4 style='margin: 0 0 14px 0; color: #f8fafc;'>How to use</h4>"
    "<p style='margin: 0; color: #c7d2fe; line-height: 1.7;'>Upload a résumé and a job description file, or paste the text directly. Your Gemini API key is loaded from Streamlit secrets.</p>"
    "</div>",
    unsafe_allow_html=True,
)

col1, col2 = st.columns(2, gap="large")


def load_text_from_upload(uploaded_file):
    if uploaded_file is None:
        return ""
    try:
        return uploaded_file.getvalue().decode("utf-8")
    except Exception:
        return ""

with col1:
    st.markdown(
        "<div style='padding: 24px; border-radius: 30px; background: linear-gradient(135deg, rgba(139, 92, 246, 0.24), rgba(236, 72, 153, 0.18)); border: 1px solid rgba(139, 92, 246, 0.36); box-shadow: 0 24px 50px rgba(15, 23, 42, 0.16);'>"
        "<h3 style='margin-top: 0; color: #ffffff;'>Résumé</h3>"
        "<p style='margin: 6px 0 16px 0; color: rgba(255,255,255,0.75);'>Upload your résumé file or paste the text below.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    resume_file = st.file_uploader("Upload résumé file", type=["txt", "md"], key="resume_upload")
    resume_file_text = load_text_from_upload(resume_file)
    if resume_file and not resume_file_text:
        st.warning("Unable to read uploaded résumé file. Please use UTF-8 encoded text.")
    resume = st.text_area("Or paste résumé", value=resume_file_text, height=360)

with col2:
    st.markdown(
        "<div style='padding: 24px; border-radius: 30px; background: linear-gradient(135deg, rgba(59, 130, 246, 0.18), rgba(16, 185, 129, 0.12)); border: 1px solid rgba(59, 130, 246, 0.32); box-shadow: 0 24px 50px rgba(15, 23, 42, 0.16);'>"
        "<h3 style='margin-top: 0; color: #ffffff;'>Job Description</h3>"
        "<p style='margin: 6px 0 16px 0; color: rgba(255,255,255,0.75);'>Upload the JD or paste it directly into the field.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    jd_file = st.file_uploader("Upload JD file", type=["txt", "md"], key="jd_upload")
    jd_file_text = load_text_from_upload(jd_file)
    if jd_file and not jd_file_text:
        st.warning("Unable to read uploaded JD file. Please use UTF-8 encoded text.")
    jd = st.text_area("Or paste job description", value=jd_file_text, height=360)

api_key = st.secrets.get("GEMINI_API_KEY")

if st.button("Score"):
    if not api_key:
        st.error("Please add GEMINI_API_KEY to .streamlit/secrets.toml before scoring.")
    elif not resume:
        st.error("Please provide résumé text or upload a résumé file.")
    elif not jd:
        st.error("Please provide job description text or upload a JD file.")
    else:
        with st.spinner("Scoring..."):
            client = genai.Client(api_key=api_key)

            prompt = f"""
You are a placement coach.

Given this résumé and job description, return only valid JSON in this exact format:

{{
  "score": 0,
  "rationale": "short explanation",
  "missing_skills": ["skill1", "skill2"],
  "suggestions": ["suggestion1", "suggestion2"],
  "technical_skills_match": 0,
  "soft_skills_match": 0,
  "experience_relevance": 0,
  "project_fit": 0,
  "learning_resources": [
    {{
      "skill": "Docker",
      "resource_type": "YouTube",
      "link": "https://youtube.com/example"
    }}
  ]
}}

Rules:
- score must be between 0 and 100.
- sub-scores must be between 0 and 100.
- missing_skills must contain only real missing skills, not generic words.
- learning_resources must suggest free learning resources.

Résumé:
{resume}

Job Description:
{jd}
"""

            resp = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            try:
                result = json.loads(resp.text)

                st.markdown(
                    "<div style='border-radius: 24px; padding: 24px; background: rgba(255,255,255,0.94); border: 1px solid rgba(148, 163, 184, 0.18); box-shadow: 0 22px 50px rgba(15, 23, 42, 0.08); margin-top: 22px;'>"
                    "<h2 style='margin: 0 0 10px 0; color: #3730a3;'>Results</h2>"
                    "<p style='margin: 0 0 18px 0; color: #475569;'>Insights from Gemini are shown below. Scroll for score breakdown, rationale, and recommendations.</p>"
                    "</div>",
                    unsafe_allow_html=True,
                )

                st.metric("Fit Score", f"{result['score']}/100")

                with st.expander("Score Breakdown", expanded=True):
                    breakdown = {
                        "Technical Skills Match": result.get("technical_skills_match", 0),
                        "Soft Skills Match": result.get("soft_skills_match", 0),
                        "Experience Relevance": result.get("experience_relevance", 0),
                        "Project Fit": result.get("project_fit", 0),
                    }
                    st.bar_chart(breakdown)

                st.markdown("<div style='padding: 18px; border-radius: 22px; background: rgba(232, 240, 254, 0.9); border: 1px solid rgba(147, 197, 253, 0.4);'>"
                            "<h4 style='margin: 0 0 10px 0; color: #1e40af;'>Rationale</h4>"
                            "</div>", unsafe_allow_html=True)
                st.write(result.get("rationale", ""))

                st.markdown("<div style='padding: 18px; border-radius: 22px; background: rgba(247, 250, 255, 0.95); border: 1px solid rgba(203, 213, 225, 0.55); margin-top: 18px;'>"
                            "<h4 style='margin: 0 0 10px 0; color: #123e75;'>Missing Skills</h4>"
                            "</div>", unsafe_allow_html=True)
                for skill in result.get("missing_skills", []):
                    st.write(f"- {skill}")

                st.markdown("<div style='padding: 18px; border-radius: 22px; background: rgba(240, 249, 255, 0.95); border: 1px solid rgba(191, 219, 254, 0.55); margin-top: 18px;'>"
                            "<h4 style='margin: 0 0 10px 0; color: #0f4c81;'>Suggestions</h4>"
                            "</div>", unsafe_allow_html=True)
                for suggestion in result.get("suggestions", []):
                    st.write(f"- {suggestion}")

                st.markdown("<div style='padding: 18px; border-radius: 22px; background: rgba(255, 244, 229, 0.95); border: 1px solid rgba(253, 230, 138, 0.55); margin-top: 18px;'>"
                            "<h4 style='margin: 0 0 10px 0; color: #92400e;'>Top Missing Skills with Learning Resources</h4>"
                            "</div>", unsafe_allow_html=True)
                for item in result.get("learning_resources", []):
                    st.write(
                        f"- **{item.get('skill', '')}** "
                        f"({item.get('resource_type', '')}): "
                        f"{item.get('link', '')}"
                    )

            except json.JSONDecodeError:
                st.error("Could not parse Gemini response as JSON.")
                st.write(resp.text)
