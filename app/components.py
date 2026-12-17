"""Reusable charts and widgets. No data loading and no page logic here."""
import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import SCEN_LABEL, season_label

MODEL_COLORS = {"BESM": "#1B998B", "CanESM2": "#E8A33D",
                "HadGEM2-ES": "#3D5A80", "MIROC5": "#C44536"}
SCEN_COLORS = {"RCP4.5": "#3D5A80", "RCP8.5": "#C44536"}


def _style(fig):
    """Shared look for every chart."""
    fig.update_layout(template="plotly_white",
                      font=dict(family="Inter, sans-serif", size=14, color="#14213D"),
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      margin=dict(t=30, b=10))
    fig.update_xaxes(gridcolor="#E5E1D6")
    fig.update_yaxes(gridcolor="#E5E1D6")
    return fig


def inject_css():
    """Colors for the page: cards, sidebar, tabs and the header banner."""
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {background: #E3F2EF;}
    [data-testid="stMetric"] {background: #FFFFFF; border-left: 6px solid #1B998B;
        border-radius: 12px; padding: 14px 18px; box-shadow: 0 1px 6px rgba(0,0,0,.10);}
    [data-testid="stMetricValue"] {color: #1B998B;}
    .hero {background: linear-gradient(120deg, #14213D 0%, #1B998B 100%); padding: 28px 34px;
        border-radius: 16px; margin-bottom: 24px;}
    .hero h1 {color: #FFFFFF; margin: 0; padding: 0; font-size: 2.1rem;}
    .hero p {color: #E3F2EF; margin: 6px 0 0 0; font-size: 1.05rem;}
    h2, h3 {color: #14213D;}
    </style>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f"<div class='hero'><h1>{title}</h1>{sub}</div>", unsafe_allow_html=True)


def _color_change(v):
    if pd.isna(v) or v == 0:
        return ""
    return ("background-color:#F8D7D2;color:#8B1E12" if v < 0
            else "background-color:#D3EFE9;color:#0B5F55")


def _color_agreement(v):
    v = str(v)
    if v.startswith("4/"):
        return "background-color:#BFE8E1;color:#0B5F55"
    if v.startswith("3/"):
        return "background-color:#D6E4F5;color:#1F3A5F"
    return "background-color:#FBE3B8;color:#7A4B00"


def _style_cells(df: pd.DataFrame, func, cols: list):
    sty = df.style
    apply = sty.map if hasattr(sty, "map") else sty.applymap
    return apply(func, subset=cols)


def kpis(items: list):
    """items = [(label, value), ...] shown as metrics in one row."""
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


def baseline_bar(df: pd.DataFrame):
    d = df.drop_duplicates(["model", "region"])
    fig = px.bar(d, x="region", y="baseline_mean", color="model", barmode="group",
                 color_discrete_map=MODEL_COLORS,
                 labels={"baseline_mean": "Mean annual rainfall (mm/year)", "region": "Region"})
    fig.update_layout(legend_title_text="Model")
    return _style(fig)


def baseline_seasonal(df: pd.DataFrame, seasons: list):
    d = df.drop_duplicates(["model", "region", "season"]).copy()
    d["season_name"] = d["season"].map(season_label)
    order = [season_label(s) for s in seasons]
    fig = px.bar(d, x="season_name", y="baseline_mean", color="model", barmode="group",
                 facet_col="region", color_discrete_map=MODEL_COLORS,
                 category_orders={"season_name": order},
                 labels={"baseline_mean": "Mean rainfall (mm/season)", "season_name": "Season"})
    fig.update_layout(legend_title_text="Model")
    return _style(fig)


def timeseries(series: pd.DataFrame, baselines: dict, span: tuple, unit: str):
    """series: model, year, value. baselines: {model: baseline_mean}. span: (start, end) of the window."""
    fig = px.line(series, x="year", y="value", color="model",
                  color_discrete_map=MODEL_COLORS,
                  labels={"value": f"Rainfall ({unit})", "year": "Year"})
    for model, base in baselines.items():
        fig.add_hline(y=base, line_dash="dot", line_color=MODEL_COLORS.get(model, "grey"),
                      opacity=0.6)
    fig.add_vrect(x0=span[0], x1=span[1], opacity=0.08, line_width=0)
    fig.update_layout(legend_title_text="Model")
    return _style(fig)


def change_bar(df: pd.DataFrame, metric: str):
    d = df.copy()
    d["Scenario"] = d["scen"].map(lambda s: SCEN_LABEL.get(s, s))
    label = "Change (%)" if metric == "change_pct" else "Change (mm)"
    fig = px.bar(d, x="model", y=metric, color="Scenario", barmode="group",
                 color_discrete_map=SCEN_COLORS, labels={metric: label, "model": "Model"})
    fig.add_hline(y=0, line_color="black", line_width=1)
    return _style(fig)


def seasonal_change_bar(df: pd.DataFrame, metric: str, seasons: list):
    d = df.copy()
    d["season_name"] = d["season"].map(season_label)
    label = "Change (%)" if metric == "change_pct" else "Change (mm)"
    fig = px.bar(d, x="season_name", y=metric, color="model", barmode="group",
                 color_discrete_map=MODEL_COLORS,
                 category_orders={"season_name": [season_label(s) for s in seasons]},
                 labels={metric: label, "season_name": "Season"})
    fig.add_hline(y=0, line_color="black", line_width=1)
    return _style(fig)


def agreement_summary(row: pd.Series):
    """Return (label, kind). 4/4 full, 3/4 majority, otherwise a split (no agreement)."""
    n, pos, neg = int(row["n_models"]), int(row["positive_models"]), int(row["negative_models"])
    top = max(pos, neg)
    way = "increase" if pos > neg else "decrease"
    if top == n:
        return f"Full agreement: all {n} models project a {way}", "success"
    if top >= n - 1:
        return f"Majority agreement: {top} of {n} models project a {way}", "info"
    return f"Split: {pos} models project an increase and {neg} a decrease (no agreement)", "warning"


def show_agreement(row: pd.Series):
    text, kind = agreement_summary(row)
    {"success": st.success, "info": st.info, "warning": st.warning}[kind](text)


def direction_table(df: pd.DataFrame) -> pd.DataFrame:
    d = df[["model", "baseline_mean", "future_mean", "change_mm", "change_pct"]].copy()
    d["direction"] = d["change_mm"].map(lambda x: "↑ wetter" if x > 0 else ("↓ drier" if x < 0 else "– no change"))
    d = d.rename(columns={"model": "Model", "baseline_mean": "Baseline (mm)",
                          "future_mean": "Future (mm)", "change_mm": "Change (mm)",
                          "change_pct": "Change (%)", "direction": "Direction"})
    d = d.round(1).reset_index(drop=True)
    return _style_cells(d, _color_change, ["Change (mm)", "Change (%)"]).hide(axis="index")


def agreement_matrix(ag: pd.DataFrame, window: str, seasons: list) -> pd.DataFrame:
    """Rows = region and scenario, columns = annual and seasons, cell = 'k/n arrow'."""
    d = ag[ag["window"] == window].copy()

    def cell(r):
        top = max(r["positive_models"], r["negative_models"])
        arrow = "↑" if r["positive_models"] > r["negative_models"] else (
            "↓" if r["negative_models"] > r["positive_models"] else "↔")
        return f"{int(top)}/{int(r['n_models'])} {arrow}"

    d["cell"] = d.apply(cell, axis=1)
    d["case"] = d["region"] + " · " + d["scen"].map(lambda s: SCEN_LABEL.get(s, s))
    m = d.pivot(index="case", columns="season", values="cell")
    cols = [c for c in ["annual"] + seasons if c in m.columns]
    m = m[cols]
    m.columns = [season_label(c) for c in cols]
    return _style_cells(m, _color_agreement, list(m.columns))


def trends_table(df: pd.DataFrame) -> pd.DataFrame:
    d = df[["model", "kendall_tau", "p_value", "sen_slope", "sen_slope_low",
            "sen_slope_high", "trend"]].copy()
    d["trend"] = d["trend"].str.replace("_", " ")
    return d.rename(columns={"model": "Model", "kendall_tau": "Kendall tau",
                             "p_value": "p-value", "sen_slope": "Sen's slope (mm/yr)",
                             "sen_slope_low": "Slope low", "sen_slope_high": "Slope high",
                             "trend": "Trend"}).round(3).reset_index(drop=True)
