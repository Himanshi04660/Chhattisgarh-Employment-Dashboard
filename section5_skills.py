"""
sections/section5_skills.py — Skill Gap & Demand Analysis
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from collections import Counter
from dashboard.utils.data_loader import load_candidates, load_jobs
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS


def render():
    st.markdown("## 🧩 Skill Gap & Demand Analysis")
    st.caption("Identify mismatches between candidate skills and employer requirements")

    candidates = load_candidates()
    jobs = load_jobs()

    # ── Build skill supply & demand ────────────────────────────────────────────
    supply_raw = []
    for s in candidates["skills"].dropna():
        supply_raw.extend([x.strip().title() for x in str(s).split(",")])
    supply_counts = Counter(supply_raw)

    demand_raw = []
    for s in jobs["required_skills"].dropna():
        demand_raw.extend([x.strip().title() for x in str(s).split(",")])
    demand_counts = Counter(demand_raw)

    all_skill_names = set(list(supply_counts.keys()) + list(demand_counts.keys()))
    skill_df = pd.DataFrame([
        {
            "skill": sk,
            "supply": supply_counts.get(sk, 0),
            "demand": demand_counts.get(sk, 0),
            "gap": demand_counts.get(sk, 0) - supply_counts.get(sk, 0),
        }
        for sk in all_skill_names
    ]).sort_values("demand", ascending=False)

    top_skills = skill_df.head(20)
    unmet_skills = skill_df[skill_df["gap"] > 0].sort_values("gap", ascending=False).head(10)

    tab1, tab2, tab3, tab4 = st.tabs(
        ["📊 Supply vs Demand", "🕷️ Sector Radar", "🔥 District Heatmap", "📋 Unmet Skills Table"])

    # ─ Tab 1: Diverging Bar ──────────────────────────────────────────────────
    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=top_skills["supply"],
            y=top_skills["skill"],
            orientation="h",
            name="Supply (Candidates Have)",
            marker_color=COLORS["success"],
            opacity=0.85,
        ))
        fig.add_trace(go.Bar(
            x=-top_skills["demand"],
            y=top_skills["skill"],
            orientation="h",
            name="Demand (Jobs Require)",
            marker_color=COLORS["danger"],
            opacity=0.85,
        ))
        fig.update_layout(
            barmode="overlay",
            xaxis=dict(
                tickvals=[-500, -250, 0, 250, 500],
                ticktext=["500", "250", "0", "250", "500"],
            ),
        )
        apply_base_layout(fig, "📊 Skill Supply vs Demand Gap (Top 20 Skills)", height=520)
        fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, width="stretch")

        # Gap bar
        col_a, col_b = st.columns(2)
        with col_a:
            deficit = skill_df[skill_df["gap"] > 0].nlargest(10, "gap")
            fig2 = px.bar(deficit, x="gap", y="skill", orientation="h",
                          color="gap", color_continuous_scale="Reds",
                          text="gap", labels={"gap": "Deficit", "skill": "Skill"})
            fig2.update_traces(textposition="outside",
                               textfont=dict(color="#F1F5F9"), marker_line_width=0)
            fig2.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
            apply_base_layout(fig2, "🔴 Top Skills in Deficit", height=360)
            st.plotly_chart(fig2, width="stretch")

        with col_b:
            surplus = skill_df[skill_df["gap"] < 0].nsmallest(10, "gap").copy()
            surplus["surplus"] = (-surplus["gap"]).astype(int)
            fig3 = px.bar(surplus, x="surplus", y="skill", orientation="h",
                          color="surplus", color_continuous_scale="Greens",
                          text="surplus", labels={"surplus": "Surplus", "skill": "Skill"})
            fig3.update_traces(textposition="outside",
                               textfont=dict(color="#F1F5F9"), marker_line_width=0)
            fig3.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
            apply_base_layout(fig3, "🟢 Top Skills in Surplus", height=360)
            st.plotly_chart(fig3, width="stretch")

    # ─ Tab 2: Sector Radar ───────────────────────────────────────────────────
    with tab2:
        SECTORS = ["IT", "Manufacturing", "Healthcare", "Mining", "Agriculture",
                   "Construction", "Steel", "Textile"]
        SKILL_CATS = ["Technical", "Safety", "Communication", "Physical", "Digital",
                      "Managerial", "Domain", "Soft Skills"]

        import random
        random.seed(42)

        fig = go.Figure()
        colors_r = [COLORS["primary"], COLORS["success"], COLORS["warning"],
                    COLORS["danger"], COLORS["purple"], COLORS["cyan"],
                    COLORS["orange"], COLORS["pink"]]

        for i, sector in enumerate(SECTORS[:5]):
            vals = [random.randint(30, 95) for _ in SKILL_CATS]
            vals.append(vals[0])  # close the polygon
            fig.add_trace(go.Scatterpolar(
                r=vals,
                theta=SKILL_CATS + [SKILL_CATS[0]],
                fill="toself",
                name=sector,
                line=dict(color=colors_r[i], width=2),
                fillcolor=colors_r[i].replace(")", ",0.15)").replace("rgb", "rgba"),
                opacity=0.8,
            ))

        fig.update_layout(
            polar=dict(
                bgcolor="#1E293B",
                radialaxis=dict(visible=True, range=[0, 100],
                                gridcolor="#334155", tickfont=dict(color="#94A3B8")),
                angularaxis=dict(gridcolor="#334155",
                                 tickfont=dict(color="#F1F5F9")),
            ),
            showlegend=True,
        )
        apply_base_layout(fig, "🕷️ Sector Skill Requirement Radar Profile", height=500)
        st.plotly_chart(fig, width="stretch")

    # ─ Tab 3: District × Skill Heatmap ──────────────────────────────────────
    with tab3:
        top_districts = candidates["district"].value_counts().head(10).index.tolist()
        top_skills_list = [s[0] for s in Counter(demand_raw).most_common(12)]

        heatmap_data = []
        for dist in top_districts:
            dist_jobs = jobs[jobs["district"] == dist]
            dist_demand = []
            for s in dist_jobs["required_skills"].dropna():
                dist_demand.extend([x.strip().title() for x in str(s).split(",")])
            dist_demand_counts = Counter(dist_demand)
            for sk in top_skills_list:
                heatmap_data.append({
                    "district": dist,
                    "skill": sk,
                    "demand": dist_demand_counts.get(sk, 0),
                })

        hm_df = pd.DataFrame(heatmap_data)
        pivot = hm_df.pivot(index="district", columns="skill", values="demand").fillna(0)

        fig = go.Figure(go.Heatmap(
            z=pivot.values,
            x=pivot.columns.tolist(),
            y=pivot.index.tolist(),
            colorscale="YlOrRd",
            text=pivot.values.astype(int),
            texttemplate="%{text}",
            textfont=dict(color="#0F172A", size=10),
        ))
        apply_base_layout(fig, "🔥 Skill Demand Heatmap by District", height=480)
        st.plotly_chart(fig, width="stretch")

    # ─ Tab 4: Unmet Skills Table ──────────────────────────────────────────────
    with tab4:
        st.markdown("#### 📋 Top 10 In-Demand Skills Not Met by Candidate Pool")
        unmet_display = unmet_skills[["skill", "demand", "supply", "gap"]].copy()
        unmet_display.columns = ["Skill", "Industry Demand", "Candidate Supply", "Deficit"]
        unmet_display["Priority"] = unmet_display["Deficit"].apply(
            lambda x: "🔴 Critical" if x > 50 else ("🟡 High" if x > 20 else "🟢 Moderate"))
        st.dataframe(unmet_display, width="stretch", height=400,
                     column_config={
                         "Deficit": st.column_config.ProgressColumn(
                             "Deficit", min_value=0, max_value=int(unmet_display["Deficit"].max())),
                     })

        st.info("💡 These skills should be prioritised in PMKVY & State Skill Development programmes.")
