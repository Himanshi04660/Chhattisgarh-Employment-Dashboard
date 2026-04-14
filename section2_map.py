"""
sections/section2_map.py — Location-wise Opportunity Map
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from dashboard.utils.data_loader import load_candidates, load_jobs
from dashboard.utils.charts import apply_base_layout, QUALITATIVE_PALETTE, COLORS


# CG district centroids (lat/lon)
DISTRICT_COORDS = {
    "Raipur": (21.2514, 81.6296), "Durg": (21.1904, 81.2849),
    "Bilaspur": (22.0796, 82.1391), "Korba": (22.3595, 82.7501),
    "Rajnandgaon": (21.0972, 81.0296), "Raigarh": (21.8974, 83.3950),
    "Jashpur": (22.8967, 84.1442), "Surguja": (23.1185, 83.0504),
    "Bastar": (19.1170, 81.9500), "Jagdalpur": (19.0784, 82.0250),
    "Kondagaon": (19.5960, 81.6630), "Kanker": (20.2690, 81.4900),
    "Dhamtari": (20.7090, 81.5490), "Mahasamund": (21.1110, 82.0990),
    "Balod": (20.7320, 81.2040), "Bemetara": (21.7180, 81.5350),
    "Mungeli": (22.0640, 81.6880), "Baloda Bazar": (21.6570, 82.1600),
    "Gariaband": (20.6340, 82.0590), "Kabirdham": (22.0040, 81.2230),
    "Gaurela-Pendra-Marwahi": (22.7680, 81.9240), "Sakti": (22.0280, 82.9560),
    "Sarangarh-Bilaigarh": (21.5900, 83.0790), "Manendragarh": (23.2040, 82.2060),
    "Mohla-Manpur": (21.0300, 80.9700), "Khairagarh": (21.4280, 80.9940),
    "Narayanpur": (19.6980, 81.2440), "Bijapur": (18.8330, 80.8000),
    "Sukma": (18.3840, 81.6580), "Dantewada": (18.8910, 81.3480),
    "Korea": (23.2160, 82.6790), "Surajpur": (23.2160, 83.0230),
    "Balrampur": (23.6530, 83.5990),
}


def render():
    st.markdown("## 🗺️ Location-wise Opportunity Map")
    st.caption("Explore job openings density, company locations, and supply-demand gaps across Chhattisgarh")

    candidates = load_candidates()
    jobs = load_jobs()

    # ── Build district summary ────────────────────────────────────────────────
    cand_by_dist = candidates.groupby("district").size().reset_index(name="unemployed_count")
    jobs_by_dist = jobs.groupby("district").agg(
        total_vacancies=("vacancies", "sum"),
        company_count=("company_name", "nunique"),
    ).reset_index()

    dist_summary = cand_by_dist.merge(jobs_by_dist, on="district", how="outer").fillna(0)
    dist_summary["lat"] = dist_summary["district"].map(lambda d: DISTRICT_COORDS.get(d, (21.0, 82.0))[0])
    dist_summary["lon"] = dist_summary["district"].map(lambda d: DISTRICT_COORDS.get(d, (21.0, 82.0))[1])
    dist_summary["gap_ratio"] = (dist_summary["unemployed_count"] /
                                 (dist_summary["total_vacancies"] + 1)).round(2)
    dist_summary["gap_color"] = dist_summary["gap_ratio"].apply(
        lambda x: "Critical" if x > 5 else ("Moderate" if x > 2 else "Good"))

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs(
        ["🗺️ District Map", "📊 Supply vs Demand", "🔥 Sector Heatmap", "📍 Block Drill-down"])

    # ─ Tab 1: Bubble Map ──────────────────────────────────────────────────────
    with tab1:
        color_map = {"Critical": "#EF4444", "Moderate": "#F59E0B", "Good": "#10B981"}
        fig = go.Figure()

        for _, row in dist_summary.iterrows():
            col = color_map.get(row["gap_color"], "#3B82F6")
            fig.add_trace(go.Scattergeo(
                lat=[row["lat"]], lon=[row["lon"]],
                mode="markers+text",
                marker=dict(
                    size=max(10, min(int(row["total_vacancies"] / 20 + 8), 45)),
                    color=col, opacity=0.8,
                    line=dict(width=1, color="#fff"),
                ),
                text=[row["district"]],
                textposition="top center",
                textfont=dict(size=9, color="#F1F5F9"),
                hovertemplate=(
                    f"<b>{row['district']}</b><br>"
                    f"Unemployed: {int(row['unemployed_count']):,}<br>"
                    f"Vacancies: {int(row['total_vacancies']):,}<br>"
                    f"Companies: {int(row['company_count'])}<br>"
                    f"Gap Status: <b>{row['gap_color']}</b><extra></extra>"
                ),
                showlegend=False,
            ))

        # Legend markers
        for label, col in color_map.items():
            fig.add_trace(go.Scattergeo(
                lat=[None], lon=[None], mode="markers",
                marker=dict(size=12, color=col),
                name=label, showlegend=True,
            ))

        fig.update_geos(
            scope="asia",
            center=dict(lat=21.3, lon=82.0),
            projection_scale=28,
            lataxis_range=[17, 25], lonaxis_range=[78, 86],
            bgcolor="#0F172A",
            landcolor="#1E293B",
            oceancolor="#0F172A",
            showland=True, showocean=True,
            showframe=False,
        )
        fig.update_layout(
            height=520,
            paper_bgcolor="#0F172A",
            geo_bgcolor="#0F172A",
            font=dict(color="#F1F5F9"),
            legend=dict(
                title="Gap Status",
                bgcolor="#1E293B88",
                bordercolor="#334155",
                borderwidth=1,
            ),
            margin=dict(l=0, r=0, t=20, b=0),
        )
        st.plotly_chart(fig, width="stretch")

        # District table
        st.markdown("#### District Summary Table")
        display_df = dist_summary[["district", "unemployed_count", "total_vacancies",
                                   "company_count", "gap_ratio", "gap_color"]].copy()
        display_df.columns = ["District", "Unemployed", "Vacancies", "Companies",
                               "Gap Ratio", "Status"]
        display_df = display_df.sort_values("Unemployed", ascending=False)
        st.dataframe(display_df, width="stretch", height=250,
                     column_config={
                         "Status": st.column_config.TextColumn("Status"),
                         "Gap Ratio": st.column_config.NumberColumn(format="%.2f"),
                     })

    # ─ Tab 2: Side-by-side Bar ────────────────────────────────────────────────
    with tab2:
        top_n = dist_summary.nlargest(15, "unemployed_count")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=top_n["district"], y=top_n["unemployed_count"],
            name="Unemployed", marker_color=COLORS["danger"], opacity=0.85,
        ))
        fig.add_trace(go.Bar(
            x=top_n["district"], y=top_n["total_vacancies"],
            name="Job Vacancies", marker_color=COLORS["success"], opacity=0.85,
        ))
        fig.update_layout(barmode="group")
        apply_base_layout(fig, "⚖️ Unemployed Candidates vs. Job Vacancies by District", height=440)
        fig.update_xaxes(tickangle=-35)
        st.plotly_chart(fig, width="stretch")

    # ─ Tab 3: District × Sector Heatmap ──────────────────────────────────────
    with tab3:
        top_districts = dist_summary.nlargest(12, "unemployed_count")["district"].tolist()
        pivot = (jobs[jobs["district"].isin(top_districts)]
                 .groupby(["district", "industry_sector"])["vacancies"]
                 .sum().reset_index()
                 .pivot(index="district", columns="industry_sector", values="vacancies")
                 .fillna(0))

        fig = go.Figure(go.Heatmap(
            z=pivot.values,
            x=pivot.columns.tolist(),
            y=pivot.index.tolist(),
            colorscale="Blues",
            text=pivot.values.astype(int),
            texttemplate="%{text}",
            textfont=dict(color="#F1F5F9", size=10),
            hovertemplate="District: %{y}<br>Sector: %{x}<br>Vacancies: %{z}<extra></extra>",
        ))
        apply_base_layout(fig, "🔥 District × Sector Vacancy Heatmap", height=460)
        st.plotly_chart(fig, width="stretch")

    # ─ Tab 4: Block Drill-down ────────────────────────────────────────────────
    with tab4:
        all_districts = sorted(candidates["district"].unique().tolist())
        selected_dist = st.selectbox("Select District for Block-level View", all_districts)

        block_cands = candidates[candidates["district"] == selected_dist]
        block_jobs = jobs[jobs["district"] == selected_dist]

        bc = block_cands.groupby("block").size().reset_index(name="candidates")
        bj = (block_jobs.groupby("city")["vacancies"].sum().reset_index()
              .rename(columns={"city": "block"}))
        bm = bc.merge(bj, on="block", how="outer").fillna(0)

        if bm.empty:
            st.info("No block-level data for this district yet.")
        else:
            fig = px.bar(bm.melt(id_vars="block", value_vars=["candidates", "vacancies"]),
                         x="block", y="value", color="variable", barmode="group",
                         color_discrete_sequence=[COLORS["danger"], COLORS["success"]])
            apply_base_layout(fig, f"📍 Block-level View — {selected_dist}", height=380)
            st.plotly_chart(fig, width="stretch")
