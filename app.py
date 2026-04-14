"""
dashboard/app.py — Main Streamlit application entry point
Chhattisgarh Employment Opportunity Dashboard v1.0
"""

import streamlit as st
import os
import sys
from datetime import datetime

# ── Path fix 
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CG Employment Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Chhattisgarh Employment Opportunity Dashboard v1.0"},
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

.stApp {
    background: linear-gradient(135deg,#0F172A 0%,#0c1526 50%,#0F172A 100%);
    background-attachment: fixed;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0F172A 0%,#1a2540 100%);
    border-right: 1px solid #1E293B;
}
[data-testid="stSidebar"] .block-container { padding:1rem !important; }

/* Main content */
.main .block-container {
    padding: 1.2rem 2rem 2rem 2rem !important;
    max-width: 100% !important;
}

/* Headings */
h1, h2, h3, h4 { color:#F1F5F9 !important; }
h2 { border-bottom:2px solid #3B82F611; padding-bottom:8px; }
p, li, span { color:#F1F5F9; }

/* Tabs */
[data-baseweb="tab-border"] { display: none !important; }
[data-testid="stTabs"] button {
    background:#1E293B !important; color:#E2E8F0 !important;
    border-radius:8px 8px 0 0 !important;
    border:1px solid #334155 !important; border-bottom:none !important;
    padding:8px 18px !important; font-weight:500 !important;
    font-size:13px !important; transition:all 0.2s;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    background:linear-gradient(135deg,#3B82F6,#60A5FA) !important;
    color:#fff !important; border-color:#3B82F6 !important;
}
[data-testid="stTabs"] button:hover {
    background:#334155 !important; color:#F1F5F9 !important;
}

/* Selectboxes & inputs */
.stSelectbox > div > div,
.stMultiSelect > div > div,
.stTextInput > div > div > input {
    background:#1E293B !important; border:1px solid #334155 !important;
    color:#F1F5F9 !important; border-radius:8px !important;
}
.stSelectbox label, .stMultiSelect label,
.stTextInput label { color:#E2E8F0 !important; font-size:13px !important; }

/* File uploader */
[data-testid="stFileUploader"] {
    background:#1E293B; border:1px dashed #475569;
    border-radius:10px; padding:8px;
}
[data-testid="stFileUploader"] label { color:#E2E8F0 !important; }
[data-testid="stFileUploader"] section button,
[data-testid="stFileUploader"] section button span,
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] div { 
    color:#334155 !important; font-weight: 600 !important; 
}

/* DataFrame */
[data-testid="stDataFrame"] {
    border:1px solid #334155 !important;
    border-radius:12px !important; overflow:hidden;
}
[data-testid="stDataFrame"] thead tr th {
    background:#1E293B !important; color:#E2E8F0 !important;
    font-size:12px !important; text-transform:uppercase; letter-spacing:.05em;
}
[data-testid="stDataFrame"] tbody tr:hover { background:#334155 !important; }

/* Alerts */
.stAlert { border-radius:10px !important; }
.stSuccess { background:#10B98120 !important; border-color:#10B98140 !important; }
.stWarning { background:#F59E0B20 !important; border-color:#F59E0B40 !important; }
.stError   { background:#EF444420 !important; border-color:#EF444440 !important; }
.stInfo    { background:#3B82F620 !important; border-color:#3B82F640 !important; }

/* Hr */
hr { border-color:#1E293B !important; margin:.8rem 0 !important; }

/* Scrollbar */
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background:#0F172A; }
::-webkit-scrollbar-thumb { background:#334155; border-radius:3px; }
::-webkit-scrollbar-thumb:hover { background:#475569; }

/* Caption */
.stCaption, small { color:#CBD5E1 !important; font-size:13px !important; }

/* Expander */
[data-testid="stExpander"] {
    background:#1E293B; border:1px solid #334155;
    border-radius:10px; margin-bottom:8px;
}
[data-testid="stExpander"] summary { color:#F1F5F9 !important; }

/* Buttons */
.stButton > button {
    background:linear-gradient(135deg,#3B82F6,#2563EB);
    border:none; color:#fff; border-radius:8px;
    font-weight:600; transition:all 0.2s;
}
.stButton > button:hover {
    background:linear-gradient(135deg,#2563EB,#1D4ED8);
    transform:translateY(-1px); box-shadow:0 4px 12px #3B82F644;
}
</style>
""", unsafe_allow_html=True)

# ── Navigation sections ───────────────────────────────────────────────────────
SECTIONS = [
    ("🏠", "Home",    "section1"),
    ("🏢", "Company-wise Openings",   "section3"),
    ("👥", "Candidate Profiles",      "section4"),
    ("🎯", "Match & Insights",        "section6"),
    ("📤", "Upload Data",    "upload"),
]

if "active_section" not in st.session_state:
    st.session_state.active_section = "upload"   # start on upload page first


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Brand
    st.markdown("""
    <div style="text-align:center;padding:16px 0 20px 0">
        <div style="font-size:40px">📊</div>
        <div style="color:#3B82F6;font-size:16px;font-weight:700;margin-top:4px">
            CG Employment
        </div>
        <div style="color:#64748B;font-size:11px">Opportunity Dashboard</div>
        <div style="margin-top:8px">
            <span style="background:#1E293B;border-radius:6px;padding:3px 10px;
                         color:#10B981;font-size:10px">● LIVE &nbsp;</span>
            <span style="color:#475569;font-size:10px">v1.0 | Mar 2026</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p style="color:#64748B;font-size:11px;'
                'text-transform:uppercase;letter-spacing:.08em;margin:0 0 8px 4px">'
                'Navigation</p>', unsafe_allow_html=True)

    for icon, label, key in SECTIONS:
        is_active = st.session_state.active_section == key
        btn_label = f"{icon}  {label}"
        if st.sidebar.button(btn_label, key=f"nav_{key}", width="stretch"):
            st.session_state.active_section = key
            st.rerun()

    st.markdown("---")

    # Data status mini-indicator
    from dashboard.utils.data_loader import all_data_ready
    ready = all_data_ready()
    if ready:
        st.markdown("""
        <div style="background:#10B98115;border:1px solid #10B98133;
                    border-radius:8px;padding:8px 12px;text-align:center">
            <span style="color:#10B981;font-size:12px">✅ Data Ready</span>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#EF444415;border:1px solid #EF444433;
                    border-radius:8px;padding:8px 12px;text-align:center">
            <span style="color:#EF4444;font-size:12px">⚠️ Upload Data First</span>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div style="text-align:center;padding:8px 0;margin-top:8px">
        <div style="color:#475569;font-size:10px">🕐 {datetime.now().strftime('%d %b %Y, %H:%M')}</div>
    </div>
    """, unsafe_allow_html=True)


# ── Section renderer ──────────────────────────────────────────────────────────
section = st.session_state.active_section


def _safe_render(module_path: str, section_name: str):
    """Import & render section; show friendly error if data missing."""
    try:
        import importlib
        mod = importlib.import_module(module_path)
        mod.render()
    except FileNotFoundError as e:
        st.error(f"⚠️ **Data not loaded** — {e}")
        st.markdown("""
        **Options:**
        1. Go to the **📤 Upload / Manage Data** tab and upload `candidates.csv` and `jobs.csv`, **or**
        2. Run `python data/generate_data.py` in the project folder to auto-generate both files
        """)
        if st.button("Go to Upload Page →"):
            st.session_state.active_section = "upload"
            st.rerun()
    except Exception as e:
        st.error(f"❌ Unexpected error in {section_name}: `{e}`")
        st.exception(e)


if section == "upload":
    from dashboard.sections.section_upload import render
    render()

elif section == "section1":
    _safe_render("dashboard.sections.section1_home", "Home / Summary KPIs")

elif section == "section3":
    _safe_render("dashboard.sections.section3_companies", "Company-wise Openings")

elif section == "section4":
    _safe_render("dashboard.sections.section4_candidates", "Candidate Profiles")

elif section == "section6":
    _safe_render("dashboard.sections.section6_ml", "Match & Insights")
