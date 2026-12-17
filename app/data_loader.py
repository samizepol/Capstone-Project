"""Cached loading of the dashboard tables (small files in app/data/)."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
ROOT = APP_DIR.parent

SEASONS = ["DJF", "MAM", "JJA", "SON"]
SEASON_LABEL = {"annual": "Annual", "DJF": "Summer (DJF)", "MAM": "Autumn (MAM)",
                "JJA": "Winter (JJA)", "SON": "Spring (SON)"}
SCEN_LABEL = {"RCP45": "RCP4.5", "RCP85": "RCP8.5"}
WINDOW_NAME = {"mid": "Mid-term", "end": "End-term"}


def scen_label(code: str) -> str:
    return SCEN_LABEL.get(code, code)


def season_label(code: str) -> str:
    return SEASON_LABEL.get(code, code)


def _read(name: str) -> pd.DataFrame:
    path = DATA_DIR / name
    if not path.exists():
        st.error(f"Missing file: {path}. Run `python -m src.build_dashboard_data` first.")
        st.stop()
    df = pd.read_csv(path)
    if "season" in df.columns:
        df["season"] = df["season"].fillna("annual")
    return df


@st.cache_data
def load_change() -> pd.DataFrame:
    return _read("change_by_region.csv")


@st.cache_data
def load_series() -> pd.DataFrame:
    return _read("regional_precipitation.csv")


@st.cache_data
def load_agreement() -> pd.DataFrame:
    return _read("agreement.csv")


@st.cache_data
def load_trends() -> pd.DataFrame:
    return _read("trends.csv")


@st.cache_data
def window_info() -> dict:
    """{'mid': {'label': 'Mid-term (2027–2063)', 'start': 2027, 'end': 2063}, ...}"""
    ch = load_change()
    g = ch.groupby("window").agg(start=("period_start", "min"), end=("period_end", "max"))
    g = g.sort_values("start")
    return {k: {"label": f"{WINDOW_NAME.get(k, k)} ({int(r.start)}–{int(r.end)})",
                "start": int(r.start), "end": int(r.end)} for k, r in g.iterrows()}


@st.cache_data
def season_list() -> list:
    present = set(load_change()["season"].unique()) - {"annual"}
    return [s for s in SEASONS if s in present] + sorted(present - set(SEASONS))


@st.cache_data
def baseline_label() -> str:
    """Baseline years from src/config.py (BASELINE); falls back to the number of years in the data."""
    try:
        sys.path.insert(0, str(ROOT))
        from src import config
        b = config.BASELINE
        return f"{b[0]}–{b[1]}"
    except Exception:
        n = int(load_change()["baseline_n_years"].iloc[0])
        return f"{n}-year model baseline"


def find_asset(name: str):
    """Find a small file (figure or table) in app/data or outputs/."""
    for folder in [DATA_DIR, DATA_DIR / "validation", ROOT / "outputs" / "figures",
                   ROOT / "outputs" / "tables"]:
        p = folder / name
        if p.exists():
            return p
    return None
