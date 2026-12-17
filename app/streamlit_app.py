"""Paraguay rainfall projections dashboard.

Run from the project root:  streamlit run app/streamlit_app.py
"""
import pandas as pd
import streamlit as st

import components as ui
import data_loader as dl

st.set_page_config(page_title="Paraguay Rainfall Projections", page_icon="🌧️", layout="wide")
ui.inject_css()

change = dl.load_change()
series = dl.load_series()
agreement = dl.load_agreement()
trends = dl.load_trends()

MODELS = sorted(change["model"].unique())
REGIONS = sorted(change["region"].unique())
SCENS = sorted(change["scen"].unique())
SEASONS = dl.season_list()
WINDOWS = dl.window_info()
BASELINE = dl.baseline_label()

PAGES = ["Overview", "Historical baseline", "Projections and change",
         "Agreement and trends", "Validation"]
page = st.sidebar.radio("Section", PAGES)


def filters(multi_models: bool = False):
    """Sidebar filters shared by the projection pages."""
    st.sidebar.header("Filters")
    region = st.sidebar.selectbox("Region", REGIONS)
    scen = st.sidebar.selectbox("Scenario", SCENS, format_func=dl.scen_label)
    window = st.sidebar.selectbox("Window", list(WINDOWS), format_func=lambda k: WINDOWS[k]["label"])
    mode = st.sidebar.radio("Rainfall", ["Annual", "Seasonal"], horizontal=True)
    season = "annual"
    if mode == "Seasonal":
        season = st.sidebar.selectbox("Season", SEASONS, format_func=dl.season_label)
    models = MODELS
    if multi_models:
        models = st.sidebar.multiselect("Models", MODELS, default=MODELS)
    return region, scen, window, season, models


def unit(season: str) -> str:
    return "mm/year" if season == "annual" else "mm/season"


# ------------------------------------------------------------------ Overview
if page == "Overview":
    ui.page_header("Rainfall projections for Paraguay",
                   "Multi-model analysis of the Chaco and Oriental regions under RCP4.5 and RCP8.5")
    ui.kpis([("Climate models", len(MODELS)), ("Scenarios", len(SCENS)),
             ("Regions", len(REGIONS)), ("Analysis windows", len(WINDOWS))])
    st.markdown(
        "This dashboard explores monthly rainfall **projections** from four climate models "
        "(" + ", ".join(MODELS) + ") for two emissions scenarios: RCP4.5 (moderate emissions) and "
        "RCP8.5 (high emissions). Changes are measured against each model's own baseline "
        f"(**{BASELINE}**), so a model's constant bias largely cancels out."
    )
    st.subheader("Periods analyzed")
    for w in WINDOWS.values():
        st.markdown(f"- {w['label']}")
    st.subheader("Key message")
    st.info("The models do not agree on the direction of rainfall change in many cases. "
            "The spread between models is part of the result, so models are always shown "
            "separately and never averaged.")
    st.subheader("Regions")
    region_map = dl.find_asset("region_map.png")
    if region_map:
        st.image(str(region_map), caption="Chaco and Oriental regions used in the analysis",
                 width=520)
    st.caption("Use the sidebar to open each section. Projections are not forecasts: they show what "
               "each model simulates under an assumed emissions path.")

# ------------------------------------------------------------ Historical baseline
elif page == "Historical baseline":
    ui.page_header("Historical baseline",
                   f"Model-simulated rainfall, {BASELINE}. These are model simulations, not observations.")
    base = change[(change["window"] == list(WINDOWS)[0])]
    base = base[base["scen"] == SCENS[0]]
    st.subheader("Mean annual rainfall")
    st.plotly_chart(ui.baseline_bar(base[base["season"] == "annual"]), width="stretch")
    if SEASONS:
        st.subheader("Mean seasonal rainfall")
        st.plotly_chart(ui.baseline_seasonal(base[base["season"] != "annual"], SEASONS),
                        width="stretch")
    st.caption("Differences between models at baseline show model bias. The next sections therefore "
               "use change relative to each model's own baseline.")

# ------------------------------------------------------ Projections and change
elif page == "Projections and change":
    ui.page_header("Projections and change", "Time series, change vs baseline and seasonal view")
    region, scen, window, season, models = filters(multi_models=True)
    info = WINDOWS[window]
    sel = change[(change["region"] == region) & (change["window"] == window)
                 & (change["season"] == season) & (change["model"].isin(models))]
    st.caption(f"{region} · {dl.scen_label(scen)} · {info['label']} · {dl.season_label(season)}")
    if not models or sel.empty:
        st.info("Select at least one model.")
    else:
        t1, t2, t3 = st.tabs(["Time series", "Change vs baseline", "Seasonal overview"])
        with t1:
            s = series[(series["region"] == region) & (series["scen"] == scen)
                       & (series["season"] == season) & (series["model"].isin(models))]
            base = sel[sel["scen"] == scen].set_index("model")["baseline_mean"].to_dict()
            st.plotly_chart(ui.timeseries(s, base, (info["start"], info["end"]), unit(season)),
                            width="stretch")
            st.caption("Dotted lines: each model's baseline mean. Shaded band: selected window.")
        with t2:
            metric_name = st.radio("Metric", ["Relative change (%)", "Absolute change (mm)"],
                                   horizontal=True)
            metric = "change_pct" if metric_name.startswith("Relative") else "change_mm"
            st.plotly_chart(ui.change_bar(sel, metric), width="stretch")
            st.dataframe(ui.direction_table(sel[sel["scen"] == scen]), width="stretch")
            st.caption("Percent changes can look large when the baseline is small (for example Chaco winter), "
                       "so check the absolute change too.")
        with t3:
            metric_name2 = st.radio("Metric ", ["Relative change (%)", "Absolute change (mm)"],
                                    horizontal=True)
            metric2 = "change_pct" if metric_name2.startswith("Relative") else "change_mm"
            sea = change[(change["region"] == region) & (change["window"] == window)
                         & (change["scen"] == scen) & (change["season"] != "annual")
                         & (change["model"].isin(models))]
            if sea.empty:
                st.info("No seasonal data available.")
            else:
                st.plotly_chart(ui.seasonal_change_bar(sea, metric2, SEASONS),
                                width="stretch")

# ------------------------------------------------------- Agreement and trends
elif page == "Agreement and trends":
    ui.page_header("Model agreement and trends", "Do the four models agree on the direction of change?")
    region, scen, window, season, _ = filters()
    st.caption(f"{region} · {dl.scen_label(scen)} · {WINDOWS[window]['label']} · {dl.season_label(season)}")
    ag = agreement[(agreement["region"] == region) & (agreement["scen"] == scen)
                   & (agreement["window"] == window) & (agreement["season"] == season)]
    if ag.empty:
        st.info("No agreement data for this selection.")
    else:
        ui.show_agreement(ag.iloc[0])
    sel = change[(change["region"] == region) & (change["scen"] == scen)
                 & (change["window"] == window) & (change["season"] == season)]
    st.subheader("Direction of change by model")
    st.dataframe(ui.direction_table(sel), width="stretch")
    st.subheader("Agreement overview for this window")
    st.caption("Each cell shows how many models share the majority direction (↑ wetter, ↓ drier, "
               "↔ split). 4/4 or 3/4 is agreement; 2/4 is a split.")
    st.dataframe(ui.agreement_matrix(agreement, window, SEASONS), width="stretch")
    with st.expander("Trend tests (Mann-Kendall and Sen's slope)"):
        tr = trends[(trends["region"] == region) & (trends["scen"] == scen)
                    & (trends["window"] == window) & (trends["season"] == season)]
        st.dataframe(ui.trends_table(tr), hide_index=True, width="stretch")
        st.caption("Secondary evidence: in projections the trend is partly set by the scenario, "
                   "so the change between periods is the main result.")

# ------------------------------------------------- Validation and limitations
else:
    ui.page_header("Validation", "How well do the models reproduce observed rainfall?")
    st.subheader("Comparison with CHIRPS observations (1981–2005)")
    table = dl.find_asset("chirps_validation.csv")
    if table is None:
        st.info("Validation results not available yet. Run `python -m src.validate_chirps` and copy "
                "the outputs to `app/data/validation/`.")
    else:
        st.dataframe(pd.read_csv(table), hide_index=True, width="stretch")
        for name, cap in [("chirps_climatology.png", "Mean monthly rainfall: CHIRPS (black) vs models"),
                          ("chirps_bias_map.png", "Model minus CHIRPS, mean annual rainfall")]:
            p = dl.find_asset(name)
            if p:
                st.image(str(p), caption=cap)
