"""
sections/section_upload.py — CSV Data Upload Page
Allows users to upload Candidates and Jobs CSV files.
Charts update automatically as soon as you upload.
"""
import streamlit as st
import pandas as pd
from dashboard.utils.data_loader import data_status, store_upload


# Map: session key → (display label, required columns hint, is_required)
UPLOAD_CONFIG = {
    "candidates": (
        "👥 Candidates Dataset",
        "candidate_id, name, age, gender, district, block, education_level, "
        "skills, work_experience_years, preferred_sector, registration_date, "
        "days_unemployed, latitude, longitude",
        True,
    ),
    "jobs": (
        "💼 Jobs / Company Dataset",
        "job_id, company_name, company_type, industry_sector, district, "
        "job_title, job_category, vacancies, required_skills, salary_min, "
        "salary_max, posting_date, job_type, latitude, longitude",
        True,
    ),
}


def _status_badge(icon: str, source: str) -> str:
    color = "#10B981" if icon == "✅" else "#EF4444"
    return (f'<span style="background:{color}22;border:1px solid {color}66;'
            f'color:{color};border-radius:20px;padding:2px 10px;font-size:12px">'
            f'{icon} {source}</span>')


def render():
    st.markdown("## 📤 Upload Your Data")

    status = data_status()

    cols = st.columns(2)
    for i, (key, (label, schema_hint, required)) in enumerate(UPLOAD_CONFIG.items()):
        icon, source, fname = status[key]
        col = cols[i % 2]

        with col:
            st.markdown(f"""
            <div style="background:#1E293B;border:1px solid #334155;
                        border-radius:12px;padding:16px;margin-bottom:12px">
                <div style="display:flex;justify-content:space-between;
                            align-items:center;margin-bottom:8px">
                    <span style="color:#F1F5F9;font-weight:600">{label}</span>
                    {_status_badge(icon, source)}
                </div>
            </div>
            """, unsafe_allow_html=True)

            uploaded = st.file_uploader(
                f"Upload {fname}",
                type=["csv"],
                key=f"uploader_{key}",
                label_visibility="collapsed",
            )

            if uploaded is not None:
                try:
                    df = store_upload(key, uploaded)
                    st.success(
                        f"✅ Loaded **{len(df):,} rows × {len(df.columns)} cols**"
                    )
                    with st.expander("Preview first 5 rows"):
                        st.dataframe(df.head(), width="stretch")
                except Exception as e:
                    st.error(f"❌ Error reading file: {e}")


