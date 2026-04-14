"""
sections/section4_candidates.py — Candidate Profile Analysis
Derived entirely from candidates.csv.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from collections import Counter
from dashboard.utils.data_loader import load_candidates
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS


def render():
    st.markdown("## 👥 Candidate Profile Analysis")
    st.caption("Demographic insights, skill composition, and candidate profiles of the unemployed pool")

    candidates = load_candidates()

    # Sidebar filters
    dist_opts = ["All Districts"] + sorted(candidates["district"].unique().tolist())
    sel_dist = st.sidebar.selectbox("📍 District", dist_opts, key="sec4_dist")
    if sel_dist != "All Districts":
        candidates = candidates[candidates["district"] == sel_dist]

    tab1, tab2, tab3 = st.tabs(
        ["📊 Demographics", "🧠 Skills & Sectors", "🔍 Candidate Lookup"])

    # ─ Tab 1: Demographics ──────────────────────────────────────────────────
    with tab1:
        col_a, col_b = st.columns(2)

        # Stacked gender × district
        with col_a:
            top_dists = candidates["district"].value_counts().head(10).index.tolist()
            gd = (candidates[candidates["district"].isin(top_dists)]
                  .groupby(["district", "gender"]).size().reset_index(name="count"))
            fig = px.bar(gd, x="district", y="count", color="gender",
                         barmode="stack",
                         color_discrete_map={
                             "Male":   COLORS["primary"],
                             "Female": COLORS["pink"],
                             "Other":  COLORS["cyan"],
                         },
                         labels={"count": "Candidates", "district": "District"})
            apply_base_layout(fig, "👫 Candidates by Gender × District (Top 10)", height=380)
            fig.update_xaxes(tickangle=-35)
            st.plotly_chart(fig, width="stretch")

        # Age histogram
        with col_b:
            fig = px.histogram(
                candidates, x="age", nbins=20,
                color_discrete_sequence=[COLORS["primary"]],
                labels={"age": "Age", "count": "Candidates"},
            )
            fig.update_traces(marker_line_color="#0F172A", marker_line_width=0.5, opacity=0.85)
            apply_base_layout(fig, "📊 Age Distribution of Candidates", height=380)
            st.plotly_chart(fig, width="stretch")



    # ─ Tab 2: Skills & Preferred Sectors ────────────────────────────────────
    with tab2:
        col_a, col_b = st.columns([1.2, 1])

        with col_a:
            # Word-cloud style bar (skill frequency)
            all_skills = []
            for s in candidates["skills"].dropna():
                all_skills.extend([x.strip() for x in str(s).split(",")])
            skill_counts = Counter(all_skills)
            skill_df = pd.DataFrame(skill_counts.most_common(20),
                                    columns=["Skill", "Count"])
            fig = px.bar(skill_df, x="Count", y="Skill", orientation="h",
                         color="Count", color_continuous_scale="Viridis",
                         text="Count")
            fig.update_traces(textposition="outside",
                              textfont=dict(color="#F1F5F9"),
                              marker_line_width=0)
            fig.update_layout(coloraxis_showscale=False,
                              yaxis=dict(autorange="reversed"))
            apply_base_layout(fig, "🛠️ Top 20 Skills in Candidate Pool", height=500)
            st.plotly_chart(fig, width="stretch")

        with col_b:
            # Preferred sector pie
            sec_counts = candidates["preferred_sector"].value_counts().reset_index()
            sec_counts.columns = ["Sector", "Count"]
            fig = px.pie(sec_counts, values="Count", names="Sector",
                         color_discrete_sequence=QUALITATIVE_PALETTE)
            apply_base_layout(fig, "🎯 Preferred Sector Distribution", height=260)
            st.plotly_chart(fig, width="stretch")

            # Sankey: Education → Sector
            st.markdown("#### Education → Preferred Sector Flow")
            edu_sec = (candidates.groupby(["education_level", "preferred_sector"])
                       .size().reset_index(name="count")
                       .nlargest(30, "count"))
            edu_labels = edu_sec["education_level"].unique().tolist()
            sec_labels = edu_sec["preferred_sector"].unique().tolist()
            all_labels = edu_labels + sec_labels
            source = [all_labels.index(e) for e in edu_sec["education_level"]]
            target = [all_labels.index(s) for s in edu_sec["preferred_sector"]]
            fig = go.Figure(go.Sankey(
                node=dict(
                    pad=15, thickness=20,
                    color=QUALITATIVE_PALETTE[:len(all_labels)],
                    label=all_labels,
                    line=dict(color="#0F172A", width=0.5),
                ),
                link=dict(
                    source=source, target=target,
                    value=edu_sec["count"].tolist(),
                    color="rgba(59,130,246,0.3)",
                ),
            ))
            apply_base_layout(fig, "", height=240)
            st.plotly_chart(fig, width="stretch")

    # ─ Tab 3: Candidate Lookup ──────────────────────────────────────────────
    with tab3:
        st.markdown("#### 🔍 Search Candidate by ID")
        cand_id = st.text_input("Enter Candidate ID (e.g. CG-C-10042)", key="cand_lookup")

        if cand_id:
            result = candidates[candidates["candidate_id"] == cand_id.strip()]
            if result.empty:
                st.warning("No candidate found with that ID.")
            else:
                r = result.iloc[0]
                st.markdown(f"""
                <div style="background:#1E293B;border:1px solid #334155;
                            border-radius:16px;padding:24px;color:#F1F5F9">
                    <h3 style="color:#3B82F6;margin:0">{r['name']}</h3>
                    <p style="color:#94A3B8">ID: {r['candidate_id']}</p>
                    <hr style="border-color:#334155">
                    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px">
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Age</b><br><span style="color:#F1F5F9;font-size:15px">{r['age']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Gender</b><br><span style="color:#F1F5F9;font-size:15px">{r['gender']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">District</b><br><span style="color:#F1F5F9;font-size:15px">{r['district']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Education</b><br><span style="color:#F1F5F9;font-size:15px">{r['education_level']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Experience</b><br><span style="color:#F1F5F9;font-size:15px">{r['work_experience_years']} yrs</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Preferred Sector</b><br><span style="color:#F1F5F9;font-size:15px">{r['preferred_sector']}</span></div>
                        <div style="grid-column:span 3"><b style="color:#64748B;font-size:11px;text-transform:uppercase">Skills</b><br><span style="color:#F1F5F9;font-size:15px">{r['skills']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Registered</b><br><span style="color:#F1F5F9;font-size:15px">{r['registration_date']}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Days Unemployed</b><br><span style="color:#F1F5F9;font-size:15px">{int(r['days_unemployed'])}</span></div>
                        <div><b style="color:#64748B;font-size:11px;text-transform:uppercase">Last Income</b><br>
                             <span style="color:#F1F5F9;font-size:15px">{'₹'+str(int(r['income_last_job'])) if r.get('income_last_job', 0) > 0 else 'N/A'}</span></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
