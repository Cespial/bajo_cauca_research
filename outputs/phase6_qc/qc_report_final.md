# FASE 6: REPORTE DE VALIDACION DE CALIDAD FINAL — BAJO CAUCA ANTIOQUENO
**Fecha:** 2026-02-16 13:51
**Region:** Bajo Cauca Antioqueno (6 municipalities, ~8,485 km2)
**Archivos validados:** 8 JSONs, 6 CSVs, 10 figuras, 1 manuscrito

---

## Resumen

| Resultado | Cantidad |
|-----------|----------|
| PASSED | 201 |
| WARNINGS | 15 |
| ERRORS | 10 |

## Checks Passed

- [x] JSON exists: classification_metrics.json
- [x] JSON non-empty: classification_metrics.json
- [x] JSON exists: change_detection_results.json
- [x] JSON non-empty: change_detection_results.json
- [x] JSON exists: ecosystem_services_results.json
- [x] JSON non-empty: ecosystem_services_results.json
- [x] JSON exists: climate_analysis_results.json
- [x] JSON non-empty: climate_analysis_results.json
- [x] JSON exists: hotspot_analysis_results.json
- [x] JSON non-empty: hotspot_analysis_results.json
- [x] JSON exists: gwr_drivers_results.json
- [x] JSON non-empty: gwr_drivers_results.json
- [x] JSON exists: feature_importance.json
- [x] JSON non-empty: feature_importance.json
- [x] JSON exists: ca_markov_results.json
- [x] JSON non-empty: ca_markov_results.json
- [x] pre_acuerdo: year=2013
- [x] pre_acuerdo: OA in valid range (0.698)
- [x] pre_acuerdo: Kappa in valid range (0.638)
- [x] pre_acuerdo: n_training > 0 (1277)
- [x] pre_acuerdo: n_validation > 0 (523)
- [x] pre_acuerdo: class 1 area >= 0
- [x] pre_acuerdo: class 2 area >= 0
- [x] pre_acuerdo: class 3 area >= 0
- [x] pre_acuerdo: class 4 area >= 0
- [x] pre_acuerdo: class 5 area >= 0
- [x] pre_acuerdo: class 6 area >= 0
- [x] pre_acuerdo: class 7 area >= 0
- [x] pre_acuerdo: class 8 area >= 0
- [x] pre_acuerdo: has 8 LULC classes (8 found)
- [x] pre_acuerdo: dense forest > 0 ha (564,819 ha)
- [x] transicion: year=2016
- [x] transicion: OA in valid range (0.671)
- [x] transicion: Kappa in valid range (0.605)
- [x] transicion: n_training > 0 (1256)
- [x] transicion: n_validation > 0 (544)
- [x] transicion: class 1 area >= 0
- [x] transicion: class 2 area >= 0
- [x] transicion: class 3 area >= 0
- [x] transicion: class 4 area >= 0
- [x] transicion: class 5 area >= 0
- [x] transicion: class 6 area >= 0
- [x] transicion: class 7 area >= 0
- [x] transicion: class 8 area >= 0
- [x] transicion: has 8 LULC classes (8 found)
- [x] transicion: dense forest > 0 ha (645,826 ha)
- [x] post_acuerdo_1: year=2020
- [x] post_acuerdo_1: OA in valid range (0.664)
- [x] post_acuerdo_1: Kappa in valid range (0.597)
- [x] post_acuerdo_1: n_training > 0 (1216)
- [x] post_acuerdo_1: n_validation > 0 (584)
- [x] post_acuerdo_1: class 1 area >= 0
- [x] post_acuerdo_1: class 2 area >= 0
- [x] post_acuerdo_1: class 3 area >= 0
- [x] post_acuerdo_1: class 4 area >= 0
- [x] post_acuerdo_1: class 5 area >= 0
- [x] post_acuerdo_1: class 6 area >= 0
- [x] post_acuerdo_1: class 7 area >= 0
- [x] post_acuerdo_1: class 8 area >= 0
- [x] post_acuerdo_1: has 8 LULC classes (8 found)
- [x] post_acuerdo_1: dense forest > 0 ha (569,418 ha)
- [x] post_acuerdo_2: year=2024
- [x] post_acuerdo_2: OA in valid range (0.706)
- [x] post_acuerdo_2: Kappa in valid range (0.647)
- [x] post_acuerdo_2: n_training > 0 (1321)
- [x] post_acuerdo_2: n_validation > 0 (479)
- [x] post_acuerdo_2: class 1 area >= 0
- [x] post_acuerdo_2: class 2 area >= 0
- [x] post_acuerdo_2: class 3 area >= 0
- [x] post_acuerdo_2: class 4 area >= 0
- [x] post_acuerdo_2: class 5 area >= 0
- [x] post_acuerdo_2: class 6 area >= 0
- [x] post_acuerdo_2: class 7 area >= 0
- [x] post_acuerdo_2: class 8 area >= 0
- [x] post_acuerdo_2: has 8 LULC classes (8 found)
- [x] post_acuerdo_2: dense forest > 0 ha (303,789 ha)
- [x] Cross-period area consistency: max diff 0.0% (threshold 20%)
- [x] T1_T2: has transitions
- [x] T1_T2: has change_rates
- [x] T1_T2: total transition area (1,744,584 ha)
- [x] T1_T2: class 1 annual rate reasonable (4.5%/yr)
- [x] T1_T2: class 2 annual rate reasonable (-6.2%/yr)
- [x] T1_T2: class 3 annual rate reasonable (-1.2%/yr)
- [x] T1_T2: class 5 annual rate reasonable (4.4%/yr)
- [x] T1_T2: class 6 annual rate reasonable (2.6%/yr)
- [x] T1_T2: class 8 annual rate reasonable (12.1%/yr)
- [x] T2_T3: has transitions
- [x] T2_T3: has change_rates
- [x] T2_T3: total transition area (1,744,604 ha)
- [x] T2_T3: class 1 annual rate reasonable (-3.1%/yr)
- [x] T2_T3: class 2 annual rate reasonable (-5.5%/yr)
- [x] T2_T3: class 3 annual rate reasonable (4.3%/yr)
- [x] T2_T3: class 5 annual rate reasonable (1.3%/yr)
- [x] T2_T3: class 6 annual rate reasonable (7.5%/yr)
- [x] T2_T3: class 8 annual rate reasonable (4.2%/yr)
- [x] T3_T4: has transitions
- [x] T3_T4: has change_rates
- [x] T3_T4: total transition area (1,744,674 ha)
- [x] T3_T4: class 1 annual rate reasonable (-15.7%/yr)
- [x] T3_T4: class 2 annual rate reasonable (-0.0%/yr)
- [x] T3_T4: class 3 annual rate reasonable (10.9%/yr)
- [x] T3_T4: class 5 annual rate reasonable (12.8%/yr)
- [x] T3_T4: class 6 annual rate reasonable (-3.1%/yr)
- [x] T3_T4: class 8 annual rate reasonable (11.0%/yr)
- [x] Hansen GFC data present
- [x] Hansen pre_acuerdo: loss > 0 (22,926 ha)
- [x] Hansen transicion: loss > 0 (39,824 ha)
- [x] Hansen post_acuerdo_1: loss > 0 (30,877 ha)
- [x] Hansen post_acuerdo_2: loss > 0 (18,547 ha)
- [x] pre_acuerdo: carbon > 0 (236 Mt)
- [x] pre_acuerdo: water yield reasonable (2434 mm)
- [x] pre_acuerdo: habitat quality 0-1 (0.190)
- [x] transicion: carbon > 0 (245 Mt)
- [x] transicion: water yield reasonable (2184 mm)
- [x] transicion: habitat quality 0-1 (0.204)
- [x] post_acuerdo_1: carbon > 0 (219 Mt)
- [x] post_acuerdo_1: water yield reasonable (1930 mm)
- [x] post_acuerdo_1: habitat quality 0-1 (0.182)
- [x] post_acuerdo_2: carbon > 0 (163 Mt)
- [x] post_acuerdo_2: water yield reasonable (1866 mm)
- [x] post_acuerdo_2: habitat quality 0-1 (0.231)
- [x] Carbon declining trend: 236 -> 163 Mt
- [x] Carbon change 2013-2016 matches stocks (diff: 0.0 Mt)
- [x] Carbon change 2016-2020 matches stocks (diff: 0.0 Mt)
- [x] Carbon change 2020-2024 matches stocks (diff: 0.0 Mt)
- [x] VIF elevation: 7.29 < 10
- [x] VIF slope: 2.63 < 10
- [x] VIF dist_rivers: 1.45 < 10
- [x] VIF dist_roads: 1.90 < 10
- [x] VIF dist_urban: 2.72 < 10
- [x] VIF pop_density: 1.10 < 10
- [x] VIF precip_annual: 2.12 < 10
- [x] VIF lst_mean: 7.05 < 10
- [x] VIF clay_content: 1.38 < 10
- [x] VIF dist_mining: 3.27 < 10
- [x] VIF mining_density: 1.13 < 10
- [x] OLS R2 valid: 0.1556
- [x] GWR R2 (0.2698) > OLS R2 (0.1556)
- [x] GWR AIC (-7861) < OLS AIC (-4163)
- [x] Comparison OLS R2 matches OLS section
- [x] Comparison GWR R2 matches GWR section
- [x] TM row 0 sums to 1.0000 (~1.0)
- [x] TM row 1 sums to 1.0000 (~1.0)
- [x] TM row 2 sums to 1.0000 (~1.0)
- [x] TM row 4 sums to 1.0000 (~1.0)
- [x] TM row 5 sums to 1.0000 (~1.0)
- [x] Scenario exists: BAU_2030
- [x] BAU_2030: class pcts sum to 99.8% (~100%)
- [x] Scenario exists: BAU_2040
- [x] BAU_2040: class pcts sum to 99.6% (~100%)
- [x] Scenario exists: Conservation_2030
- [x] Conservation_2030: class pcts sum to 99.9% (~100%)
- [x] Scenario exists: Conservation_2040
- [x] Conservation_2040: class pcts sum to 99.6% (~100%)
- [x] Scenario exists: Mining Regulation_2030
- [x] Mining Regulation_2030: class pcts sum to 99.8% (~100%)
- [x] Scenario exists: Mining Regulation_2040
- [x] Mining Regulation_2040: class pcts sum to 99.6% (~100%)
- [x] Conservation forest (34.6%) >= BAU forest (27.64%)
- [x] Table exists: table01_accuracy.csv
- [x] table01_accuracy.csv: has data rows (4 rows)
- [x] Table exists: table02_class_areas.csv
- [x] table02_class_areas.csv: has data rows (8 rows)
- [x] Table exists: table03_change_rates.csv
- [x] table03_change_rates.csv: has data rows (18 rows)
- [x] Table exists: table04_ecosystem_services.csv
- [x] table04_ecosystem_services.csv: has data rows (4 rows)
- [x] Table exists: table05_gwr_results.csv
- [x] table05_gwr_results.csv: has data rows (11 rows)
- [x] Table exists: table06_camarkov_projections.csv
- [x] table06_camarkov_projections.csv: has data rows (7 rows)
- [x] Table01 OA 2013 (69.8%) matches JSON (69.8%)
- [x] Table01 OA 2016 (67.1%) matches JSON (67.1%)
- [x] Table01 OA 2020 (66.4%) matches JSON (66.4%)
- [x] Table01 OA 2024 (70.6%) matches JSON (70.6%)
- [x] Table04 Carbon 2013 (236.2 Mt) matches JSON (236.2 Mt)
- [x] Table04 Carbon 2016 (244.8 Mt) matches JSON (244.8 Mt)
- [x] Table04 Carbon 2020 (219.1 Mt) matches JSON (219.1 Mt)
- [x] Table04 Carbon 2024 (162.7 Mt) matches JSON (162.7 Mt)
- [x] No [XX] placeholders remaining (0 found)
- [x] No 'to be populated' remaining (0 found)
- [x] Manuscript mentions Bajo Cauca
- [x] Manuscript cites study area ~8,485 km2
- [x] Manuscript mentions 6 municipalities
- [x] Manuscript addresses H1
- [x] Manuscript addresses H2
- [x] Manuscript addresses H3
- [x] Manuscript addresses H4
- [x] Manuscript cites Olofsson et al.
- [x] Manuscript cites Pontius (QD/AD)
- [x] Manuscript cites Hansen GFC
- [x] Total area T1 (1,744,655) vs T4 (1,744,674): 0.0% diff
- [x] T1 class 1: change det (564,812) vs clf (564,819) = 0.0% diff
- [x] T1 class 2: change det (504,961) vs clf (504,976) = 0.0% diff
- [x] T1 class 3: change det (446,080) vs clf (446,128) = 0.0% diff
- [x] T1 carbon: pixel-based (256 Tg) vs Olofsson-based (236 Tg) = 8.4% diff (expected: different areas)
- [x] pre_acuerdo: OA (0.698) > chance level (0.125 for 8 classes)
- [x] transicion: OA (0.671) > chance level (0.125 for 8 classes)
- [x] post_acuerdo_1: OA (0.664) > chance level (0.125 for 8 classes)
- [x] post_acuerdo_2: OA (0.706) > chance level (0.125 for 8 classes)
- [x] Elevation negatively associated with deforestation (-0.022)

## Warnings

- [!] pre_acuerdo: total area reasonable (1,744,655 ha)
- [!] transicion: total area reasonable (1,744,604 ha)
- [!] post_acuerdo_1: total area reasonable (1,744,674 ha)
- [!] post_acuerdo_2: total area reasonable (1,744,674 ha)
- [!] Manuscript references Fig. 1
- [!] Manuscript references Fig. 2
- [!] Manuscript references Fig. 3
- [!] Manuscript references Fig. 4
- [!] Manuscript references Fig. 5
- [!] Manuscript references Fig. 6
- [!] Manuscript references Fig. 7
- [!] Manuscript references Fig. 8
- [!] Manuscript references Fig. 9
- [!] Manuscript references Fig. 10
- [!] T1 total area (17,447 km2) in expected ~8,485 km2 range

## Errors

- [X] Figure exists: fig01_study_area.png
- [X] Figure exists: fig02_lulc_maps.png
- [X] Figure exists: fig03_area_trends.png
- [X] Figure exists: fig04_transition_matrices.png
- [X] Figure exists: fig05_deforestation_rates.png
- [X] Figure exists: fig06_hotspots.png
- [X] Figure exists: fig07_ecosystem_services.png
- [X] Figure exists: fig08_gwr_coefficients.png
- [X] Figure exists: fig09_future_scenarios.png
- [X] Figure exists: fig10_climate_deforestation.png

---

## Datos Validados

### Phase 3 JSONs
- classification_metrics.json: 4 periods, 8 classes (incl. mining), OA/Kappa/confusion matrices
- change_detection_results.json: 3 transition matrices + Hansen GFC
- ecosystem_services_results.json: Carbon, water yield, habitat quality
- climate_analysis_results.json: Precipitation, LST, SPI, trends
- hotspot_analysis_results.json: Moran's I, Gi* counts
- gwr_drivers_results.json: OLS, GWR, VIF, 8 drivers
- feature_importance.json: RF importance per period
- ca_markov_results.json: Transition matrix, 6 scenarios (BAU, Conservation, Mining Regulation)

### Phase 4 Figures (10)
- fig01_study_area_choropleth.png (2025 KB)
- fig02_lulc_choropleth_4panel.png (5598 KB)
- fig03_deforestation_choropleth.png (2143 KB)
- fig04a_lulc_composition.png (167 KB)
- fig04b_forest_trend.png (236 KB)
- fig05_transition_matrices.png (325 KB)
- fig06_deforestation_rates.png (269 KB)
- fig06_hotspot_choropleth.png (2176 KB)
- fig07_carbon_choropleth.png (2130 KB)
- fig08_ecosystem_services.png (476 KB)
- fig10_gwr_choropleth_4panel.png (4151 KB)
- fig11_camarkov_scenarios.png (226 KB)
- fig_s1_feature_importance.png (209 KB)
- fig_s2_climate.png (276 KB)

### Phase 4 Tables (6)
- table01_accuracy.csv
- table02_class_areas.csv
- table03_change_rates.csv
- table04_ecosystem_services.csv
- table05_gwr_results.csv
- table06_camarkov_projections.csv

### Phase 5 Manuscript
- Manuscript validated for structural completeness and key references
