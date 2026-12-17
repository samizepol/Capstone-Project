# Findings

All results are **projections** from four climate models (BESM, CanESM2, HadGEM2-ES, MIROC5) under two emissions scenarios (RCP4.5 and RCP8.5), for rainfall only. Changes are measured against each model's own 1976–2005 baseline, for a mid-term window (2027–2063) and an end-term window (2064–2099). Models are shown separately and never averaged. Results are preliminary: no bias correction was applied (see `limitations.md` and `validation.md`).

Sources: `app/data/change_by_region.csv` (change), `app/data/agreement.csv` (model agreement).

## 1. Baseline rainfall in the models

- Mean annual baseline rainfall simulated by the models is 536–614 mm in the Chaco and 951–1,240 mm in Oriental, so Oriental is about twice as wet as the Chaco.
- All four models are drier than CHIRPS observations (by about 28–45%), so these absolute values should not be read as real rainfall (see `validation.md`).

## 2. Annual change

Relative change (%) in mean annual rainfall compared with each model's baseline:

| Region | Scenario | Window | BESM | CanESM2 | HadGEM2-ES | MIROC5 |
|---|---|---|---|---|---|---|
| Chaco | RCP4.5 | Mid-term (2027–2063) | -13.7 | +14.9 | -8.4 | +4.6 |
| Chaco | RCP4.5 | End-term (2064–2099) | -13.6 | +16.7 | -2.5 | +0.3 |
| Chaco | RCP8.5 | Mid-term (2027–2063) | -21.7 | +17.2 | -11.4 | +5.5 |
| Chaco | RCP8.5 | End-term (2064–2099) | -31.5 | -3.8 | -6.3 | +17.1 |
| Oriental | RCP4.5 | Mid-term (2027–2063) | -8.9 | +7.3 | -6.3 | +2.8 |
| Oriental | RCP4.5 | End-term (2064–2099) | -4.2 | +6.3 | -2.7 | +3.3 |
| Oriental | RCP8.5 | Mid-term (2027–2063) | -12.0 | +8.4 | -11.6 | +4.0 |
| Oriental | RCP8.5 | End-term (2064–2099) | -21.9 | -17.7 | -6.8 | +16.4 |

Absolute change (mm/year):

| Region | Scenario | Window | BESM | CanESM2 | HadGEM2-ES | MIROC5 |
|---|---|---|---|---|---|---|
| Chaco | RCP4.5 | Mid-term (2027–2063) | -81 | +80 | -51 | +25 |
| Chaco | RCP4.5 | End-term (2064–2099) | -80 | +90 | -16 | +1 |
| Chaco | RCP8.5 | Mid-term (2027–2063) | -128 | +92 | -70 | +29 |
| Chaco | RCP8.5 | End-term (2064–2099) | -186 | -20 | -39 | +91 |
| Oriental | RCP4.5 | Mid-term (2027–2063) | -100 | +90 | -77 | +27 |
| Oriental | RCP4.5 | End-term (2064–2099) | -48 | +78 | -33 | +32 |
| Oriental | RCP8.5 | Mid-term (2027–2063) | -135 | +104 | -142 | +38 |
| Oriental | RCP8.5 | End-term (2064–2099) | -247 | -219 | -83 | +156 |

**Finding 1: the models do not agree on the direction of annual change.** No case has all four models agreeing. In 6 of the 8 region–scenario–window cases the models split two against two. The only cases with a majority are the end-term under RCP8.5, in both regions, where three models project less rainfall (BESM, CanESM2 and HadGEM2-ES) and MIROC5 projects more (+17.1% in the Chaco and +16.4% in Oriental).

**Finding 2: the direction depends more on the model than on the scenario.** BESM and HadGEM2-ES project a decrease in all 8 annual cases. MIROC5 projects an increase in all 8, although +0.3% in the Chaco under RCP4.5 end-term is essentially no change. CanESM2 projects an increase in 6 of 8 and a decrease only under RCP8.5 in the end-term. Each model also projects the same direction in both regions.

**Finding 3: the spread between models grows with higher emissions and with time.** In the Chaco the models range from −13.7% to +14.9% (28.6 percentage points) under RCP4.5 mid-term, and from −31.5% to +17.1% (48.6 points) under RCP8.5 end-term. In Oriental the range grows from 16.2 points (−8.9% to +7.3%) to 38.3 points (−21.9% to +16.4%).

## 3. Seasonal change

Agreement among the four models in the 32 seasonal cases (2 regions × 2 scenarios × 2 windows × 4 seasons):

| Season | All 4 agree | 3 of 4 agree | Split (2 of 4) | Direction of the majority |
|---|---|---|---|---|
| Summer (DJF) | 0 | 7 | 1 | Decrease in all 7 |
| Autumn (MAM) | 0 | 4 | 4 | Increase in 3, decrease in 1 |
| Winter (JJA) | 2 | 5 | 1 | Decrease in all 7 |
| Spring (SON) | 1 | 1 | 6 | Increase in both |
| **Total** | **3** | **17** | **12** | |

**Finding 4: summer and winter drying is the most consistent seasonal signal.** In 7 of 8 cases for summer (DJF) and 7 of 8 for winter (JJA), at least three of four models project a decrease. For summer, BESM and HadGEM2-ES project decreases of about 2% to 28% in every case, while CanESM2 and MIROC5 change sign between cases.

**Finding 5: only three seasonal cases have full agreement.**
- Winter (JJA) decrease under RCP8.5 end-term in the Chaco (between −3 and −32 mm per season, −10% to −46%) and in Oriental (between −8 and −44 mm, −3% to −22%).
- Spring (SON) increase in Oriental under RCP4.5 end-term (between +4 and +46 mm, +1% to +17%).

**Finding 6: autumn and spring are mostly uncertain.** Autumn (MAM) is split in 4 of 8 cases and spring (SON) in 6 of 8.

**Finding 7: the largest seasonal changes come from single models.** The largest decreases are BESM in the Chaco under RCP8.5 end-term in autumn (−48.1%, −76 mm) and winter (−45.5%, −32 mm). The largest increases are MIROC5 in Oriental under RCP8.5 end-term in autumn (+32.4%) and spring (+31.6%, +85 mm).

**Caution on percentages.** Winter baselines in the Chaco are small (30 to 100 mm per season), so large percentage changes there correspond to only a few millimetres. Absolute changes should be read together with percentages.

## 4. Data notes

- The windows are 37 years (mid-term) and 36 years (end-term) against a 30-year baseline.
- HadGEM2-ES RCP4.5 has no December 2099, so its end-term uses 35 complete years.

## 5. What the results support

- **Supported:** Oriental is much wetter than the Chaco in all models. Summer and winter rainfall tends to decrease in most models, with more consistency than the annual signal. The uncertainty between models is large and grows under RCP8.5.
- **Not supported:** a single best estimate of annual rainfall change for either region, or a claim that rainfall will increase or decrease overall. Four older models, no bias correction and large model disagreement do not allow it.

## 6. Recommendations


1. Plan with the range across models instead of one number. Annual changes span from about −32% to +17% by the end of the century in the Chaco under RCP8.5.
2. Give particular attention to the drier summers and winters that most models project, because they are the most consistent seasonal signal. In the dry Chaco winter the absolute amounts are small.
3. Treat autumn and spring changes as uncertain until more models or observations are added.
4. Monitor observed rainfall and update the assessment as new data become available.
5. Next steps for the project: add more models, apply bias correction and extend to temperature.
