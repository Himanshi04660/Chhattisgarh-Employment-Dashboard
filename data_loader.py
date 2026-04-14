"""
utils/data_loader.py
Centralized data loading with two modes:
  1. FILE mode   – reads from /data/*.csv (pre-generated)
  2. UPLOAD mode – reads from st.session_state uploaded DataFrames

Only two datasets are used: candidates.csv and jobs.csv
"""
import streamlit as st
import pandas as pd
import io
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


# ─── Helpers ───────────────────────────────────────────────────────────────────
def _path(filename: str) -> str:
    return os.path.join(DATA_DIR, filename)


def _file_exists(filename: str) -> bool:
    return os.path.isfile(_path(filename))


def _from_session(key: str) -> "pd.DataFrame | None":
    """Return uploaded DataFrame from session state, or None."""
    return st.session_state.get(f"uploaded_{key}", None)


# ─── Public loaders (cached per session) ──────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def _cached_csv(path: str, parse_dates_str: str) -> pd.DataFrame:
    dates = [c for c in parse_dates_str.split(",") if c]
    return pd.read_csv(path, parse_dates=dates if dates else False)


def _smart_load(filename: str, session_key: str,
                parse_dates: "list[str] | None" = None) -> pd.DataFrame:
    """Session-state data is returned directly; disk data goes through cache."""
    df = _from_session(session_key)
    if df is not None:
        return df
    if _file_exists(filename):
        return _cached_csv(_path(filename), ",".join(parse_dates or []))
    raise FileNotFoundError(
        f"'{filename}' not found. "
        f"Please upload it in the '📤 Upload Data' tab or run: python data/generate_data.py"
    )


# ─── Individual loaders ────────────────────────────────────────────────────────
def load_candidates() -> pd.DataFrame:
    return _smart_load("candidates.csv", "candidates",
                       parse_dates=["registration_date", "last_active_date"])


def load_jobs() -> pd.DataFrame:
    return _smart_load("jobs.csv", "jobs",
                       parse_dates=["posting_date", "application_deadline"])


# ─── Upload helpers ────────────────────────────────────────────────────────────
def data_status() -> dict:
    """Return dict of filename → (available, source) for the upload UI."""
    core_files = {
        "candidates": "candidates.csv",
        "jobs":       "jobs.csv",
    }
    result = {}
    for key, fname in core_files.items():
        if _from_session(key) is not None:
            result[key] = ("✅", "Uploaded", fname)
        elif _file_exists(fname):
            result[key] = ("✅", "From disk", fname)
        else:
            result[key] = ("❌", "Missing", fname)
    return result


def all_data_ready() -> bool:
    """True if both required files are available."""
    status = data_status()
    return all(v[0] == "✅" for v in status.values())


def store_upload(key: str, uploaded_file) -> pd.DataFrame:
    """Parse an uploaded file to DataFrame and store in session state."""
    raw = uploaded_file.read()
    df  = pd.read_csv(io.BytesIO(raw))
    st.session_state[f"uploaded_{key}"] = df
    # Clear cache so dashboard re-reads fresh data
    _cached_csv.clear()
    return df
