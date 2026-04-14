"""
sections/section6_ml.py — Job-Candidate Match Insights
Derived entirely from candidates.csv and jobs.csv.
Computes skill overlap, education fit, salary ranges and sector match on the fly.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from collections import Counter
from dashboard.utils.data_loader import load_candidates, load_jobs
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS


EDU_ORDER = {"8th": 1, "10th": 2, "12th": 3, "Graduate": 4,
             "Post-Graduate": 5, "Diploma": 3}


def _compute_match(candidates: pd.DataFrame, jobs: pd.DataFrame,
                   sample_size: int = 200) -> pd.DataFrame:
    """Compute a sample of candidate-job match scores on the fly."""
    import random
    random.seed(42)

    cand_sample = candidates.sample(min(sample_size, len(candidates)), random_state=42)
    job_sample  = jobs.sample(min(100, len(jobs)), random_state=42)

    rows = []
    for _, c in cand_sample.iterrows():
        for _, j in job_sample.iterrows():
            c_skills = set(x.strip().lower() for x in str(c.get("skills", "")).split(","))
            j_skills = set(x.strip().lower() for x in str(j.get("required_skills", "")).split(","))
            overlap   = len(c_skills & j_skills) / max(len(j_skills), 1)
            c_edu     = EDU_ORDER.get(c.get("education_level", "10th"), 2)
            j_edu     = EDU_ORDER.get(j.get("required_education", "10th"), 2)
            edu_fit   = 1 if c_edu >= j_edu else 0
            exp_gap   = float(c.get("work_experience_years", 0)) - float(j.get("experience_required", 0))
            sec_match = 1 if c.get("preferred_sector") == j.get("industry_sector") else 0
            raw_prob  = (0.40 * overlap + 0.25 * edu_fit + 0.20 * sec_match
                         + 0.15 * min(max(exp_gap / 5 + 0.5, 0), 1))
            prob  = round(min(0.95, max(0.05, raw_prob)), 4)
            rows.append({
                "candidate_id":        c.get("candidate_id", ""),
                "candidate_name":      c.get("name", ""),
                "district":            c.get("district", ""),
                "preferred_sector":    c.get("preferred_sector", ""),
                "job_id":              j.get("job_id", ""),
                "job_title":           j.get("job_title", ""),
                "company_name":        j.get("company_name", ""),
                "industry_sector":     j.get("industry_sector", ""),
                "skill_overlap_score": round(overlap, 4),
                "education_fit":       edu_fit,
                "experience_gap":      round(exp_gap, 2),
                "sector_match":        sec_match,
                "match_probability":   prob,
                "match_label":         1 if prob >= 0.5 else 0,
            })
    return pd.DataFrame(rows)


def render():
    st.markdown("## 🤖 Job-Candidate Match Insights")

    candidates = load_candidates()
    jobs = load_jobs()

    # ─ Match Analysis ─────────────────────────────────────────────────────────

    with st.spinner("Analysing candidate-job matches…"):
        ms = _compute_match(candidates, jobs)

    # KPI row
    good_matches = (ms["match_label"] == 1).sum()
    avg_prob = ms["match_probability"].mean()
    top_sector = ms[ms["match_label"] == 1]["industry_sector"].mode()[0] if good_matches else "—"

    c1, c2, c3, c4 = st.columns(4)
    for col, icon, label, val, color in [
        (c1, "🎯", "Pairs Analysed",    f"{len(ms):,}",          COLORS["primary"]),
        (c2, "✅", "Good Matches (≥50%)",f"{good_matches:,}",     COLORS["success"]),
        (c3, "⭐", "Avg Match Score",   f"{avg_prob:.1%}",        COLORS["warning"]),
        (c4, "🏭", "Top Match Sector",  top_sector,               COLORS["purple"]),
    ]:
        col.markdown(f"""
        <div style="background:#1E293B;border:1px solid {color}44;
                    border-radius:12px;padding:16px;text-align:center">
            <div style="font-size:24px">{icon}</div>
            <div style="color:{color};font-size:20px;font-weight:700">{val}</div>
            <div style="color:#94A3B8;font-size:11px">{label}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Good matches by sector (full width now)
    sec_matches = (ms[ms["match_label"] == 1]
                   .groupby("industry_sector").size()
                   .sort_values(ascending=True).reset_index())
    sec_matches.columns = ["Sector", "Good Matches"]
    fig = px.bar(sec_matches, x="Good Matches", y="Sector", orientation="h",
                 color="Good Matches", color_continuous_scale="Greens",
                 text="Good Matches")
    fig.update_traces(textposition="outside",
                      textfont=dict(color="#F1F5F9"), marker_line_width=0)
    fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    apply_base_layout(fig, "✅ Good Matches by Sector", height=360)
    st.plotly_chart(fig, width="stretch")


    # Top matches table
    st.markdown("#### 🏆 Top 15 Candidate-Job Pairs by Match Score")
    top_matches = (ms.sort_values("match_probability", ascending=False)
                   .head(15)
                   .reset_index(drop=True))
    top_matches.index += 1

    for i, row in top_matches.iterrows():
        prob  = row["match_probability"]
        color = (COLORS["success"] if prob > 0.75
                 else COLORS["warning"] if prob > 0.5
                 else COLORS["danger"])
        st.markdown(f"""
        <div style="background:#1E293B;border-left:4px solid {color};
                    border-radius:8px;padding:12px 16px;margin-bottom:8px;
                    display:flex;justify-content:space-between;align-items:center">
            <div>
                <span style="color:{color};font-weight:700;font-size:15px">#{i}</span>
                &nbsp;&nbsp;
                <span style="color:#F1F5F9">
                    <b>{row['candidate_name']}</b> ({row['district']})
                    &nbsp;→&nbsp;
                    <b>{row['job_title']}</b> @ {row['company_name']}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
