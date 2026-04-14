"""
sections/section1_home.py — Home / Summary KPIs
Derived entirely from candidates.csv and jobs.csv.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from dashboard.utils.data_loader import load_candidates, load_jobs
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS


def kpi_card(col, icon, label, value, color, delta=None):
    delta_html = f'<p style="color:#94A3B8;font-size:12px;margin:0">{delta}</p>' if delta else ""
    col.markdown(f"""
    <div style="
        background:linear-gradient(135deg,{color}22,{color}11);
        border:1px solid {color}44;
        border-radius:16px;
        padding:20px 16px;
        text-align:center;
        height:130px;
        display:flex;flex-direction:column;justify-content:center;
    ">
        <div style="font-size:28px">{icon}</div>
        <div style="color:{color};font-size:26px;font-weight:700;margin:4px 0">{value}</div>
        <div style="color:#94A3B8;font-size:12px;font-weight:500">{label}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def render():
    st.markdown("## 🏠 State Employment Overview")

    candidates = load_candidates()
    jobs = load_jobs()

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    total_unemployed  = len(candidates)
    total_vacancies   = int(jobs["vacancies"].sum())
    companies_hiring  = jobs["company_name"].nunique()
    sectors_covered   = jobs["industry_sector"].nunique()
    avg_salary        = int((jobs["salary_min"] + jobs["salary_max"]).mean() / 2)
    c1, c2, c3, c4, c5 = st.columns(5)
    kpi_card(c1, "👥", "Registered Unemployed",  f"{total_unemployed:,}",   COLORS["primary"])
    kpi_card(c2, "💼", "Job Openings Available",  f"{total_vacancies:,}",   COLORS["success"])
    kpi_card(c3, "🏢", "Companies Hiring",        f"{companies_hiring}",     COLORS["warning"])
    kpi_card(c4, "🏭", "Sectors Covered",         f"{sectors_covered}",      COLORS["purple"])
    kpi_card(c5, "💰", "Avg Job Salary (₹/mo)",   f"₹{avg_salary:,}",        COLORS["cyan"])

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 1: Education donut + Top districts bar ────────────────────────────
    col_a, col_b = st.columns([1, 1.4])

    with col_a:
        edu_counts = candidates["education_level"].value_counts().reset_index()
        edu_counts.columns = ["Education", "Count"]
        fig = go.Figure(go.Pie(
            labels=edu_counts["Education"],
            values=edu_counts["Count"],
            hole=0.55,
            marker=dict(colors=QUALITATIVE_PALETTE),
            textinfo="label+percent",
            textfont=dict(size=11, color="#F1F5F9"),
        ))
        fig.update_layout(
            annotations=[dict(text="Education<br>Level", x=0.5, y=0.5,
                              font_size=13, showarrow=False, font_color="#94A3B8")],
            showlegend=False,
        )
        apply_base_layout(fig, "📊 Candidates by Education Level", height=340)
        st.plotly_chart(fig, width="stretch")

    with col_b:
        top_dist = (candidates.groupby("district").size()
                    .sort_values(ascending=False).head(10).reset_index())
        top_dist.columns = ["District", "Count"]
        fig = px.bar(top_dist, x="Count", y="District", orientation="h",
                     color="Count", color_continuous_scale="Blues")
        fig.update_traces(marker_line_width=0)
        fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
        apply_base_layout(fig, "📍 Top 10 Districts by Unemployed Candidates", height=340)
        st.plotly_chart(fig, width="stretch")

    # ── Row 2: Sector openings + Registrations by month (derived from candidates) ──
    col_c, col_d = st.columns([1, 1.4])

    with col_c:
        sector_openings = (jobs.groupby("industry_sector")["vacancies"]
                           .sum().sort_values(ascending=True).tail(8).reset_index())
        sector_openings.columns = ["Sector", "Vacancies"]
        fig = px.bar(sector_openings, x="Vacancies", y="Sector", orientation="h",
                     color="Sector", color_discrete_sequence=QUALITATIVE_PALETTE)
        fig.update_layout(showlegend=False)
        apply_base_layout(fig, "🏭 Top Sectors by Job Openings", height=340)
        st.plotly_chart(fig, width="stretch")

    with col_d:
        # Derive monthly candidate registrations from candidates.csv
        cand_copy = candidates.copy()
        cand_copy["reg_month"] = pd.to_datetime(
            cand_copy["registration_date"], errors="coerce"
        ).dt.to_period("M").astype(str)
        monthly_reg = (cand_copy.groupby("reg_month").size()
                       .reset_index(name="Registrations")
                       .sort_values("reg_month").tail(18))
        monthly_reg.columns = ["Month", "Registrations"]

        # Derive monthly job postings from jobs.csv
        jobs_copy = jobs.copy()
        jobs_copy["post_month"] = pd.to_datetime(
            jobs_copy["posting_date"], errors="coerce"
        ).dt.to_period("M").astype(str)
        monthly_posts = (jobs_copy.groupby("post_month")["vacancies"]
                         .sum().reset_index()
                         .sort_values("post_month").tail(18))
        monthly_posts.columns = ["Month", "Vacancies Posted"]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=monthly_reg["Month"], y=monthly_reg["Registrations"],
            mode="lines+markers", name="Candidate Registrations",
            line=dict(color=COLORS["primary"], width=3),
            marker=dict(size=6), fill="tozeroy",
            fillcolor="rgba(59,130,246,0.15)"
        ))
        fig.add_trace(go.Scatter(
            x=monthly_posts["Month"], y=monthly_posts["Vacancies Posted"],
            mode="lines+markers", name="Job Vacancies Posted",
            line=dict(color=COLORS["success"], width=3),
            marker=dict(size=6), fill="tozeroy",
            fillcolor="rgba(16,185,129,0.15)"
        ))
        fig.update_xaxes(tickangle=-35)
        apply_base_layout(fig, "📈 Monthly Trend: Registrations vs Vacancies Posted", height=340)
        st.plotly_chart(fig, width="stretch")


