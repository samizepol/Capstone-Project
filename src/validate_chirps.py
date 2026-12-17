"""Validate historical GCM rainfall against CHIRPS v3 (monthly, 0.05 deg).

Put this file in src/ and run from the project root:
    python -m src.validate_chirps

Needs: pip install rasterio requests duckdb pandas numpy matplotlib

Outputs
    data/external/chirps/chirps_on_model_grid.parquet   (cache, ignored by git)
    outputs/tables/chirps_validation.csv
    outputs/figures/chirps_climatology.png
    outputs/figures/chirps_bias_map.png

Period: 1981-2005 (CHIRPS starts in 1981, the historical model runs end in 2005).
TODO: move the constants below into src/config.py (the project rule is "no hard-coded paths").
"""
import time
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.windows import from_bounds

# ---------------------------------------------------------------- settings
ROOT = Path(__file__).resolve().parents[1]
PRECIP = ROOT / "data/processed/climate_precip.parquet"
REGIONS = ROOT / "data/processed/grid_regions.parquet"
CHIRPS_DIR = ROOT / "data/external/chirps"
CACHE = CHIRPS_DIR / "chirps_on_model_grid.parquet"
OUT_T = ROOT / "outputs/tables"
OUT_F = ROOT / "outputs/figures"

YEARS = list(range(1981, 2006))
URL = ("https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/tifs/"
       "chirps-v3.0.{y}.{m:02d}.tif")
SEASONS = {"DJF": [12, 1, 2], "MAM": [3, 4, 5], "JJA": [6, 7, 8], "SON": [9, 10, 11]}
MODELS = ["BESM", "CanESM2", "HadGEM2-ES", "MIROC5"]


# ---------------------------------------------------------------- helpers
def load_grid() -> pd.DataFrame:
    g = pd.read_parquet(REGIONS)[["lat", "lon", "region", "weight"]].copy()
    g["lat"], g["lon"] = g["lat"].round(3), g["lon"].round(3)
    return g


def nearest_index(values: np.ndarray, grid_values: np.ndarray, max_dist: float):
    """Index of the nearest grid value for each pixel; -1 if farther than max_dist."""
    idx = np.abs(values[:, None] - grid_values[None, :]).argmin(axis=1)
    dist = np.abs(values - grid_values[idx])
    idx[dist > max_dist] = -1
    return idx


def chirps_month_on_grid(tif: Path, bounds, ulat, ulon) -> pd.DataFrame:
    """Read one CHIRPS month, crop to Paraguay, average pixels onto each model cell."""
    west, south, east, north = bounds
    with rasterio.open(tif) as src:
        win = from_bounds(west, south, east, north, src.transform)
        arr = src.read(1, window=win, masked=True).astype("float32").filled(np.nan)
        tr = src.window_transform(win)
    arr[arr < 0] = np.nan  # nodata is -9999
    rows, cols = np.indices(arr.shape)
    lon, lat = tr * (cols.ravel() + 0.5, rows.ravel() + 0.5)  # pixel centres
    val = arr.ravel()
    ok = ~np.isnan(val)
    lat, lon, val = np.asarray(lat)[ok], np.asarray(lon)[ok], val[ok]
    half_lat, half_lon = np.median(np.diff(ulat)) / 2, np.median(np.diff(ulon)) / 2
    i = nearest_index(lat, ulat, half_lat)
    j = nearest_index(lon, ulon, half_lon)
    keep = (i >= 0) & (j >= 0)
    df = pd.DataFrame({"lat": ulat[i[keep]], "lon": ulon[j[keep]], "value": val[keep]})
    return df.groupby(["lat", "lon"], as_index=False)["value"].mean()


def download_tif(url: str, dest: Path, max_tries: int = 8):
    """Download one file, waiting and retrying when the server says 429 (too many requests)."""
    for attempt in range(max_tries):
        r = requests.get(url, stream=True, timeout=180)
        if r.status_code in (429, 500, 502, 503, 504):
            wait = int(r.headers.get("Retry-After", 0)) or min(30 * 2 ** attempt, 600)
            print(f"  server busy ({r.status_code}), waiting {wait}s...")
            time.sleep(wait)
            continue
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
        return
    raise RuntimeError(f"Could not download {url}; run the script again later.")


def build_chirps(grid: pd.DataFrame) -> pd.DataFrame:
    """Download CHIRPS 1981-2005, average onto the model grid, cache every month.

    Safe to stop and run again: months already processed are skipped.
    """
    if CACHE.exists():
        return pd.read_parquet(CACHE)
    month_dir = CHIRPS_DIR / "months"
    month_dir.mkdir(parents=True, exist_ok=True)
    ulat, ulon = np.sort(grid["lat"].unique()), np.sort(grid["lon"].unique())
    pad_lat, pad_lon = np.median(np.diff(ulat)), np.median(np.diff(ulon))
    bounds = (ulon.min() - pad_lon, ulat.min() - pad_lat,
              ulon.max() + pad_lon, ulat.max() + pad_lat)
    frames = []
    for y in YEARS:
        for m in range(1, 13):
            piece = month_dir / f"{y}_{m:02d}.parquet"
            if piece.exists():
                frames.append(pd.read_parquet(piece))
                continue
            tmp = CHIRPS_DIR / f"tmp_{y}_{m:02d}.tif"
            download_tif(URL.format(y=y, m=m), tmp)
            df = chirps_month_on_grid(tmp, bounds, ulat, ulon)
            tmp.unlink()  # keep disk small: delete the global file right away
            df["year"], df["month"] = y, m
            df.to_parquet(piece, index=False)
            frames.append(df)
            time.sleep(2)  # be gentle with the server
        print(f"CHIRPS {y} done")
    out = pd.concat(frames, ignore_index=True)
    out.to_parquet(CACHE, index=False)
    return out


def load_models() -> pd.DataFrame:
    q = f"""SELECT model, year, month, round(lat,3) AS lat, round(lon,3) AS lon, value
            FROM read_parquet('{PRECIP.as_posix()}')
            WHERE scen = 'historical' AND year BETWEEN {YEARS[0]} AND {YEARS[-1]}"""
    return duckdb.sql(q).df()


def regional_monthly(df: pd.DataFrame, grid: pd.DataFrame) -> pd.DataFrame:
    """cos(lat)-weighted regional mean per model, year, month (mm/month)."""
    d = df.merge(grid, on=["lat", "lon"], how="inner")
    d["wv"] = d["value"] * d["weight"]
    s = d.groupby(["model", "region", "year", "month"], as_index=False)[["wv", "weight"]].sum()
    s["value"] = s["wv"] / s["weight"]
    return s[["model", "region", "year", "month", "value"]]


# ---------------------------------------------------------------- main
def main():
    OUT_T.mkdir(parents=True, exist_ok=True)
    OUT_F.mkdir(parents=True, exist_ok=True)
    grid = load_grid()

    chirps = build_chirps(grid)
    chirps["model"] = "CHIRPS"
    models = load_models()

    # compare the same cells only (cells that have CHIRPS data)
    cells = chirps[["lat", "lon"]].drop_duplicates()
    models = models.merge(cells, on=["lat", "lon"], how="inner")
    allv = pd.concat([chirps[models.columns], models], ignore_index=True)

    # ---- regional monthly series, annual means, climatology
    reg = regional_monthly(allv, grid)
    annual = reg.groupby(["model", "region", "year"], as_index=False)["value"].sum()
    annual_mean = annual.groupby(["model", "region"])["value"].mean().rename("annual_mm")
    clim = reg.groupby(["model", "region", "month"], as_index=False)["value"].mean()

    rows = []
    for region in sorted(reg["region"].unique()):
        ref = clim[(clim.model == "CHIRPS") & (clim.region == region)].set_index("month")["value"]
        ref_ann = annual_mean[("CHIRPS", region)]
        for m in MODELS:
            c = clim[(clim.model == m) & (clim.region == region)].set_index("month")["value"]
            row = {
                "model": m, "region": region,
                "chirps_annual_mm": round(ref_ann, 1),
                "model_annual_mm": round(annual_mean[(m, region)], 1),
                "bias_mm": round(annual_mean[(m, region)] - ref_ann, 1),
                "bias_pct": round(100 * (annual_mean[(m, region)] - ref_ann) / ref_ann, 1),
                "seasonal_cycle_rmse_mm": round(float(np.sqrt(((c - ref) ** 2).mean())), 1),
                "seasonal_cycle_corr": round(float(np.corrcoef(c, ref)[0, 1]), 3),
            }
            for s, months in SEASONS.items():
                r_s, m_s = ref.loc[months].sum(), c.loc[months].sum()
                row[f"bias_pct_{s}"] = round(100 * (m_s - r_s) / r_s, 1)
            rows.append(row)
    table = pd.DataFrame(rows)

    # ---- spatial pattern: mean annual rainfall per cell, model vs CHIRPS
    cell = allv.groupby(["model", "lat", "lon"], as_index=False)["value"].mean()
    cell["annual"] = cell["value"] * 12
    wide = cell.pivot(index=["lat", "lon"], columns="model", values="annual").reset_index()
    wide = wide.merge(grid[["lat", "lon", "region"]], on=["lat", "lon"])
    sp = []
    for _, r in table.iterrows():
        w = wide[wide.region == r["region"]]
        sp.append(round(float(np.corrcoef(w[r["model"]], w["CHIRPS"])[0, 1]), 3))
    table["spatial_corr"] = sp
    table.to_csv(OUT_T / "chirps_validation.csv", index=False)
    print(table.to_string(index=False))

    # ---- figure 1: seasonal cycle per region
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, region in zip(axes, sorted(reg["region"].unique())):
        for name in ["CHIRPS"] + MODELS:
            d = clim[(clim.model == name) & (clim.region == region)]
            ax.plot(d["month"], d["value"], lw=3 if name == "CHIRPS" else 1.6,
                    color="black" if name == "CHIRPS" else None, label=name)
        ax.set_title(f"{region} (1981-2005)")
        ax.set_xlabel("Month")
        ax.set_xticks(range(1, 13))
    axes[0].set_ylabel("Mean rainfall (mm/month)")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(OUT_F / "chirps_climatology.png", dpi=200)
    plt.close(fig)

    # ---- figure 2: bias map (model minus CHIRPS, mm/year)
    fig, axes = plt.subplots(2, 2, figsize=(10, 9), sharex=True, sharey=True)
    lim = max(abs(wide[m] - wide["CHIRPS"]).max() for m in MODELS)
    for ax, m in zip(axes.ravel(), MODELS):
        sc = ax.scatter(wide["lon"], wide["lat"], c=wide[m] - wide["CHIRPS"],
                        cmap="BrBG", vmin=-lim, vmax=lim, s=14)
        ax.set_title(m)
    fig.colorbar(sc, ax=axes, label="Model minus CHIRPS (mm/year)", shrink=0.8)
    fig.savefig(OUT_F / "chirps_bias_map.png", dpi=200)
    plt.close(fig)
    print("Saved table and figures.")


if __name__ == "__main__":
    main()