"""
sections/section3_companies.py — Company-wise Openings
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from dashboard.utils.data_loader import load_jobs
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS, SECTOR_COLORS


def render():
    st.markdown("## 🏢 Company-wise Job Openings")
    st.caption("Explore hiring activity, salary benchmarks, and company profiles across Chhattisgarh")

    jobs = load_jobs()

    # Sidebar sub-filter
    sectors = ["All Sectors"] + sorted(jobs["industry_sector"].unique().tolist())
    sel_sector = st.sidebar.selectbox("🏭 Filter by Sector", sectors, key="sec3_sector")
    sel_type = st.sidebar.selectbox("🏛️ Company Type",
                                    ["All Types"] + sorted(jobs["company_type"].unique().tolist()),
                                    key="sec3_type")

    fjobs = jobs.copy()
    if sel_sector != "All Sectors":
        fjobs = fjobs[fjobs["industry_sector"] == sel_sector]
    if sel_type != "All Types":
        fjobs = fjobs[fjobs["company_type"] == sel_type]

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 Top Companies", "📂 Treemap", "💰 Salary Analysis",
         "🔍 Company Profile"])

    # ─ Tab 1: Top 20 companies ──────────────────────────────────────────────
    with tab1:
        col_a, col_b = st.columns([1.2, 1])

        with col_a:
            top20 = (fjobs.groupby("company_name")["vacancies"]
                     .sum().sort_values(ascending=True).tail(20).reset_index())
            top20.columns = ["Company", "Vacancies"]
            fig = px.bar(top20, x="Vacancies", y="Company", orientation="h",
                         color="Vacancies", color_continuous_scale="Blues",
                         text="Vacancies")
            fig.update_traces(textposition="outside", textfont_color="#F1F5F9",
                              marker_line_width=0)
            fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
            apply_base_layout(fig, "🏆 Top 20 Companies by Total Vacancies", height=540)
            st.plotly_chart(fig, width="stretch")

        with col_b:
            # Grouped bar: company_type × job_category
            cat_split = (fjobs.groupby(["company_type", "job_category"])["vacancies"]
                         .sum().reset_index())
            fig = px.bar(cat_split, x="company_type", y="vacancies", color="job_category",
                         barmode="group",
                         color_discrete_sequence=QUALITATIVE_PALETTE,
                         labels={"vacancies": "Vacancies", "company_type": "Company Type"})
            apply_base_layout(fig, "📂 Vacancies by Company Type & Job Category", height=540)
            st.plotly_chart(fig, width="stretch")

    # ─ Tab 2: Treemap ────────────────────────────────────────────────────────
    with tab2:
        treemap_data = (fjobs.groupby(["industry_sector", "company_name"])["vacancies"]
                        .sum().reset_index())
        fig = px.treemap(
            treemap_data,
            path=["industry_sector", "company_name"],
            values="vacancies",
            color="industry_sector",
            color_discrete_map=SECTOR_COLORS,
        )
        fig.update_traces(
            textinfo="label+value",
            textfont=dict(size=12, color="#F1F5F9"),
            marker_line_width=1,
            marker_line_color="#0F172A",
        )
        apply_base_layout(fig, "🌳 Companies by Sector (Size = Total Vacancies)", height=520)
        st.plotly_chart(fig, width="stretch")

    # ─ Tab 3: Salary Scatter ─────────────────────────────────────────────────
    with tab3:
        scatter_df = fjobs.dropna(subset=["salary_min", "salary_max", "experience_required"]).copy()
        scatter_df["avg_salary"] = (scatter_df["salary_min"] + scatter_df["salary_max"]) / 2
        fig = px.scatter(
            scatter_df,
            x="experience_required",
            y="avg_salary",
            size="vacancies",
            color="industry_sector",
            hover_data=["company_name", "job_title", "district"],
            color_discrete_sequence=QUALITATIVE_PALETTE,
            labels={
                "experience_required": "Experience Required (years)",
                "avg_salary": "Average Salary (₹/month)",
            },
        )
        fig.update_traces(
            marker=dict(opacity=0.75, line=dict(width=0.5, color="#0F172A")),
        )
        apply_base_layout(fig, "💰 Salary Range vs. Experience Required", height=480)
        st.plotly_chart(fig, width="stretch")

        # Salary by sector box
        fig2 = px.box(
            fjobs, x="industry_sector", y="salary_max",
            color="industry_sector",
            color_discrete_sequence=QUALITATIVE_PALETTE,
            points="outliers",
            labels={"salary_max": "Max Salary (₹)", "industry_sector": "Sector"},
        )
        fig2.update_layout(showlegend=False)
        apply_base_layout(fig2, "📦 Salary Distribution by Sector", height=380)
        st.plotly_chart(fig2, width="stretch")



    # ─ Tab 4: Company Profile Card ───────────────────────────────────────────
    with tab4:
        companies = sorted(fjobs["company_name"].unique().tolist())
        sel_company = st.selectbox("🔍 Select a Company", companies, key="sec3_company")

        co_jobs = fjobs[fjobs["company_name"] == sel_company]
        if co_jobs.empty:
            st.info("No data found for this company.")
            return

        c_info = co_jobs.iloc[0]

        # Card
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#1E293B,#0F172A);
                    border:1px solid #334155;border-radius:16px;padding:24px;margin-bottom:16px">
            <h2 style="color:#3B82F6;margin:0">{sel_company}</h2>
            <p style="color:#94A3B8;margin:4px 0">
                {c_info.get('company_type','—')} &nbsp;|&nbsp;
                {c_info.get('industry_sector','—')} &nbsp;|&nbsp;
                📍 {c_info.get('district','—')}
            </p>
            <hr style="border-color:#334155;margin:12px 0">
            <div style="display:flex;gap:40px;flex-wrap:wrap">
                <div><span style="color:#94A3B8;font-size:12px">TOTAL VACANCIES</span>
                     <h3 style="color:#10B981;margin:0">{int(co_jobs['vacancies'].sum()):,}</h3></div>
                <div><span style="color:#94A3B8;font-size:12px">ROLES AVAILABLE</span>
                     <h3 style="color:#F59E0B;margin:0">{co_jobs['job_title'].nunique()}</h3></div>
                <div><span style="color:#94A3B8;font-size:12px">SALARY RANGE</span>
                     <h3 style="color:#8B5CF6;margin:0">
                        ₹{int(co_jobs['salary_min'].min()):,} – ₹{int(co_jobs['salary_max'].max()):,}
                     </h3></div>
                <div><span style="color:#94A3B8;font-size:12px">DISTRICT</span>
                     <h3 style="color:#06B6D4;margin:0">{c_info.get('district','—')}</h3></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Role breakdown
        role_df = (co_jobs.groupby("job_title")
                   .agg(vacancies=("vacancies", "sum"),
                        min_salary=("salary_min", "min"),
                        max_salary=("salary_max", "max"),
                        exp_req=("experience_required", "mean"),
                        deadline=("application_deadline", "max"))
                   .reset_index()
                   .sort_values("vacancies", ascending=False))
        st.markdown("#### Available Roles")
        st.dataframe(role_df, width="stretch",
                     column_config={
                         "vacancies": st.column_config.NumberColumn("Vacancies"),
                         "min_salary": st.column_config.NumberColumn("Min Salary ₹", format="₹%d"),
                         "max_salary": st.column_config.NumberColumn("Max Salary ₹", format="₹%d"),
                         "exp_req": st.column_config.NumberColumn("Exp. Required (yrs)", format="%.1f"),
                     })
