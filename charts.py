"""
utils/charts.py — Shared Plotly theme and colour palette
"""
import plotly.graph_objects as go
import plotly.express as px

# ─── Colour Palette ───────────────────────────────────────────────────────────
COLORS = {
    "primary":    "#3B82F6",   # Blue
    "success":    "#10B981",   # Green
    "warning":    "#F59E0B",   # Amber
    "danger":     "#EF4444",   # Red
    "purple":     "#8B5CF6",   # Violet
    "cyan":       "#06B6D4",   # Cyan
    "orange":     "#F97316",   # Orange
    "pink":       "#EC4899",   # Pink
    "bg":         "#0F172A",   # Dark bg
    "card":       "#1E293B",   # Card bg
    "border":     "#334155",   # Border
    "text":       "#F1F5F9",   # Light text
    "muted":      "#94A3B8",   # Muted text
}

SECTOR_COLORS = {
    "IT": "#3B82F6",
    "Manufacturing": "#F59E0B",
    "Agriculture": "#10B981",
    "Healthcare": "#EC4899",
    "Mining": "#8B5CF6",
    "Construction": "#F97316",
    "Textile": "#06B6D4",
    "Education": "#EF4444",
    "Retail": "#84CC16",
    "Steel": "#A78BFA",
}

PLOTLY_TEMPLATE = "plotly_dark"

LAYOUT_BASE = dict(
    paper_bgcolor="rgba(30,41,59,0.0)",
    plot_bgcolor="rgba(30,41,59,0.0)",
    font=dict(family="Inter, sans-serif", color="#F1F5F9"),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(
        bgcolor="rgba(15,23,42,0.7)",
        bordercolor="#334155",
        borderwidth=1,
        font=dict(color="#F1F5F9"),
    ),
)


def apply_base_layout(fig, title="", height=380):
    """Apply consistent dark theme to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#F1F5F9"), x=0),
        height=height,
        **LAYOUT_BASE,
    )
    fig.update_xaxes(
        gridcolor="#1E293B",
        zerolinecolor="#334155",
        tickfont=dict(color="#94A3B8"),
    )
    fig.update_yaxes(
        gridcolor="#1E293B",
        zerolinecolor="#334155",
        tickfont=dict(color="#94A3B8"),
    )
    return fig


QUALITATIVE_PALETTE = [
    "#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6",
    "#06B6D4", "#F97316", "#EC4899", "#84CC16", "#A78BFA"
]
