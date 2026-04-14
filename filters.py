"""
utils/filters.py — Sidebar filter components
"""
import streamlit as st


DISTRICTS = [
    "All Districts", "Raipur", "Durg", "Bilaspur", "Korba", "Rajnandgaon",
    "Raigarh", "Jashpur", "Surguja", "Bastar", "Jagdalpur", "Kondagaon",
    "Kanker", "Dhamtari", "Mahasamund", "Balod", "Bemetara", "Mungeli",
    "Baloda Bazar", "Gariaband", "Kabirdham", "Gaurela-Pendra-Marwahi",
    "Sakti", "Sarangarh-Bilaigarh", "Manendragarh", "Mohla-Manpur",
    "Khairagarh", "Narayanpur", "Bijapur", "Sukma", "Dantewada",
    "Korea", "Surajpur", "Balrampur"
]

SECTORS = ["All Sectors", "IT", "Manufacturing", "Agriculture", "Healthcare",
           "Mining", "Construction", "Textile", "Education", "Retail", "Steel"]

EDUCATION_LEVELS = ["All Levels", "8th", "10th", "12th", "Graduate", "Post-Graduate", "Diploma"]

JOB_TYPES = ["All Types", "Full-time", "Part-time", "Contract", "Apprenticeship"]


def render_filters(show_district=True, show_sector=True, show_edu=False, show_job_type=False):
    """Render sidebar filters and return selected values."""
    st.sidebar.markdown("### 🔍 Filters")

    selected = {}

    if show_district:
        selected["district"] = st.sidebar.selectbox("📍 District", DISTRICTS, key="filter_district")

    if show_sector:
        selected["sector"] = st.sidebar.selectbox("🏭 Sector", SECTORS, key="filter_sector")

    if show_edu:
        selected["education"] = st.sidebar.selectbox("🎓 Education Level", EDUCATION_LEVELS, key="filter_edu")

    if show_job_type:
        selected["job_type"] = st.sidebar.selectbox("💼 Job Type", JOB_TYPES, key="filter_job_type")

    st.sidebar.markdown("---")
    return selected


def apply_candidate_filters(df, filters):
    if filters.get("district") and filters["district"] != "All Districts":
        df = df[df["district"] == filters["district"]]
    if filters.get("sector") and filters["sector"] != "All Sectors":
        df = df[df["preferred_sector"] == filters["sector"]]
    if filters.get("education") and filters["education"] != "All Levels":
        df = df[df["education_level"] == filters["education"]]
    return df


def apply_job_filters(df, filters):
    if filters.get("district") and filters["district"] != "All Districts":
        df = df[df["district"] == filters["district"]]
    if filters.get("sector") and filters["sector"] != "All Sectors":
        df = df[df["industry_sector"] == filters["sector"]]
    if filters.get("job_type") and filters["job_type"] != "All Types":
        df = df[df["job_type"] == filters["job_type"]]
    return df
