# Validation

This document compares the historical simulations of the four climate models with observed rainfall. It evaluates model bias. It does **not** correct it.

## 1. Purpose

The historical files (1961–2005) are model simulations, not observations. Before interpreting the projections, we check how closely each model reproduces rainfall in Paraguay.

## 2. Data and method

- **Reference:** CHIRPS v3.0 monthly rainfall (satellite estimates adjusted with rain gauge data, 0.05°).
- **Models:** BESM, CanESM2, HadGEM2-ES and MIROC5, `historical` runs.
- **Period:** 1981–2005. CHIRPS starts in 1981 and the historical runs end in 2005, so this is the overlap. It does not cover the full historical period (1961–2005) or the full baseline (1976–2005).
- **Grid:** CHIRPS pixels were averaged onto the 882 model grid cells. Only cells with CHIRPS data were used, and the same cells were used for the models.
- **Regions:** Chaco and Oriental, with the same cos(latitude) weights used in the rest of the project.
- **Metrics:**
  - Bias: model minus CHIRPS in mean annual rainfall (mm and %), and in each season (%).
  - Seasonal cycle: correlation and RMSE of the 12-month mean rainfall.
  - Spatial pattern: correlation of mean annual rainfall across grid cells.
- Models are not compared with CHIRPS year by year, because free-running climate models do not reproduce the weather of specific years.
- Code: `src/validate_chirps.py`. Outputs: `outputs/tables/chirps_validation.csv`, `chirps_climatology.png`, `chirps_bias_map.png`.

## 3. Results

Mean annual rainfall, 1981–2005 (bias = model minus CHIRPS):

| Region | Model | CHIRPS (mm/yr) | Model (mm/yr) | Bias (mm) | Bias (%) | Seasonal-cycle corr. | Spatial corr. |
|---|---|---|---|---|---|---|---|
| Chaco | BESM | 958.9 | 600.2 | -358.7 | -37.4 | 0.868 | 0.819 |
| Chaco | CanESM2 | 958.9 | 530.8 | -428.1 | -44.6 | 0.970 | 0.772 |
| Chaco | HadGEM2-ES | 958.9 | 618.4 | -340.5 | -35.5 | 0.795 | 0.927 |
| Chaco | MIROC5 | 958.9 | 538.1 | -420.8 | -43.9 | 0.933 | 0.890 |
| Oriental | BESM | 1707.0 | 1142.3 | -564.8 | -33.1 | 0.606 | 0.786 |
| Oriental | CanESM2 | 1707.0 | 1227.9 | -479.1 | -28.1 | 0.933 | 0.868 |
| Oriental | HadGEM2-ES | 1707.0 | 1219.8 | -487.2 | -28.5 | 0.429 | 0.842 |
| Oriental | MIROC5 | 1707.0 | 954.4 | -752.6 | -44.1 | 0.723 | 0.625 |

Seasonal bias (%):

| Region | Model | DJF | MAM | JJA | SON |
|---|---|---|---|---|---|
| Chaco | BESM | -51.0 | -39.3 | -15.2 | -22.2 |
| Chaco | CanESM2 | -45.4 | -43.2 | -63.2 | -38.8 |
| Chaco | HadGEM2-ES | -49.0 | -47.7 | +17.0 | -19.7 |
| Chaco | MIROC5 | -29.4 | -59.9 | -63.0 | -42.0 |
| Oriental | BESM | -28.0 | -50.7 | -23.9 | -26.7 |
| Oriental | CanESM2 | -28.0 | -25.5 | -44.7 | -21.2 |
| Oriental | HadGEM2-ES | -42.8 | -41.9 | +3.4 | -18.8 |
| Oriental | MIROC5 | -23.2 | -62.5 | -53.3 | -43.1 |

The seasonal-cycle RMSE ranges from about 38 to 69 mm/month.

## 4. Interpretation

- **All four models are drier than CHIRPS** in both regions, by about 28% to 45% in mean annual rainfall. The bias is negative in nearly every season. The exceptions are HadGEM2-ES in winter (JJA).
- **The least biased cases** are HadGEM2-ES in Chaco (-35.5%) and CanESM2 and HadGEM2-ES in Oriental (about -28%). **The most biased** are CanESM2 in Chaco and MIROC5 in both regions (about -44%).
- **Seasonal timing is mostly captured.** The seasonal-cycle correlation is above 0.79 in Chaco for all models. In Oriental it is weaker for BESM (0.61) and HadGEM2-ES (0.43), so those models place the wet and dry months less reliably there.
- **Spatial patterns are reasonable.** Spatial correlations range from 0.63 to 0.93, so the models place wetter and drier areas roughly correctly even though the amounts are too low.
- **Units.** The dataset does not document its units. They were inferred as mm/month from the magnitude of the values, the seasonal cycle and the spatial gradient (values in mm/day would imply more than 20,000 mm/year). The bias is not constant across months (for example HadGEM2-ES in Chaco: -49% in DJF and +17% in JJA), so it is not a unit or scale error. The size of the bias also depends on the reference dataset: about 32–44% against CHIRPS for the country mean, and a smaller gap against CRU.

## 5. Implications for the projections

- Absolute rainfall values from the models should **not** be read as real rainfall in Paraguay, because the models underestimate it.
- The project reports change relative to each model's own baseline. This removes much of a constant bias, but not bias that changes in the future.
- Because baselines are low, percentage changes can be larger than they would be against observed rainfall. Absolute changes (mm) are shown next to percentages for this reason.
- The models differ in how biased they are, so differences between models in the projections are partly differences in bias.
- No bias correction was applied (for example delta change or quantile mapping). It is suggested as future work.

## 6. Limitations of this validation

- Only 1981–2005 is compared, and CHIRPS is itself an estimate with few rain gauges in the Chaco, so it is a reference and not the truth.
- Only one reference dataset was used. Comparing with a second one (for example ERA5 or GPCC) would show how much the result depends on CHIRPS.
- Averages over 25 years do not test how well the models reproduce interannual variability or extremes. Monthly data does not allow daily extremes.

## 7. Comparison with the literature

Lovino et al. (2021) evaluated 19 bias-corrected CMIP6 models for Paraguay under SSP scenarios and project a slight decrease in rainfall in the western Chaco and an increase in the humid east. Our four models are CMIP5 under RCP scenarios and are not bias-corrected, so the comparison is qualitative. 
