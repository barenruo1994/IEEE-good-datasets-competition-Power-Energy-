# SOH First Pass — Curve-Shape Features (cycles 1–10)

Targets: multiple SOH proxies (baseline cycle = 7)

## Data
- source: data_clean/cycles_clean.csv
- source: data_clean/records_clean.csv
- cycles used: 1–10

## Feature set
- curve_shape: per-step voltage/time slopes and dv/dt statistics from main charge/discharge steps
- added: charge/discharge plateau times for top 10/20/30% of voltage change
- added: *_t_top{pct}drop_s and *_t_top{pct}drop_frac for pct in {10,20,30}
- added: threshold times (t_v50_s, t_v70_s, t_v90_s), AUC of V-t, slope at q10/q50/q90, dv/dt quantiles

## Target summary (per cycle)
| cycle_id | soh_capacity_retention | soh_energy_retention | soh_vauc_retention | soh_t_v70_retention | soh_t_v90_retention | soh_mean_v_retention | soh_hybrid_cap_energy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.0 | 0.14207586241250156 | 0.1394190396378339 | 0.13942017322228473 | 0.022786612864941845 | 0.09052132701421801 | 0.9814048789775975 | 0.14074745102516772 |
| 2.0 | 0.14208677377193835 | 0.13885682689981682 | 0.13884785471711145 | 0.030619511037265606 | 0.1066350710900474 | 0.9773748839261253 | 0.14047180033587758 |
| 3.0 | 0.14208155529568597 | 0.13761123302346476 | 0.13760899804831464 | 0.04462378352717778 | 0.11800947867298578 | 0.9686510456244344 | 0.13984639415957537 |
| 4.0 | 0.14208487614421023 | 0.1360233006185852 | 0.13601923508308966 | 0.08402563493947306 | 0.131042654028436 | 0.9574612257193181 | 0.1390540883813977 |
| 5.0 | 0.14208226690608403 | 0.1325940836990704 | 0.13260241256290486 | 0.1258010918585331 | 0.131042654028436 | 0.9333579622464236 | 0.1373381753025772 |
| 6.0 | 0.14208345292341412 | 0.12813828316687975 | 0.1281474781003247 | 0.10135295513885592 | 0.10710900473933649 | 0.9020238485106664 | 0.13511086804514694 |
| 7.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| 8.0 | 0.9976374534784703 | 0.9937363928534402 | 0.9937392911607867 | 0.9966769522905293 | 0.9976303317535545 | 0.9960983226934772 | 0.9956869231659553 |
| 9.0 | 0.9533041256798843 | 0.9456426892905276 | 0.9456977532468557 | 0.9539520531687633 | 0.9537914691943128 | 0.9919675450952354 | 0.949473407485206 |
| 10.0 | nan | nan | nan | nan | nan | nan | nan |

## Target variance ranking
| target | std | var |
| --- | --- | --- |
| soh_t_v70_retention | 0.4327838425992134 | 0.1873018544149407 |
| soh_t_v90_retention | 0.41035549239568764 | 0.16839163013930725 |
| soh_vauc_retention | 0.39829984467273094 | 0.1586427662663216 |
| soh_energy_retention | 0.39829155612965694 | 0.15863616368418365 |
| soh_hybrid_cap_energy | 0.3975971052638873 | 0.1580834581142227 |
| soh_capacity_retention | 0.39691116105396634 | 0.1575384697692076 |
| soh_mean_v_retention | 0.03040186858349933 | 0.0009242736133683636 |

## LOOCV results
| target | feature_set | model | notes | mae | rmse | r2 |
| --- | --- | --- | --- | --- | --- | --- |
| soh_capacity_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_capacity_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_capacity_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_capacity_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_energy_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_energy_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_energy_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_energy_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_vauc_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_vauc_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_vauc_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_vauc_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_t_v70_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_t_v70_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_t_v70_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_t_v70_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_t_v90_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_t_v90_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_t_v90_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_t_v90_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_mean_v_retention | curve_shape | OLS | NA | nan | nan | nan |
| soh_mean_v_retention | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_mean_v_retention | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_mean_v_retention | curve_shape | PLS | sklearn not available | nan | nan | nan |
| soh_hybrid_cap_energy | curve_shape | OLS | NA | nan | nan | nan |
| soh_hybrid_cap_energy | curve_shape | Ridge | alpha=0.1 | nan | nan | nan |
| soh_hybrid_cap_energy | curve_shape | Tree | sklearn not available | nan | nan | nan |
| soh_hybrid_cap_energy | curve_shape | PLS | sklearn not available | nan | nan | nan |

## Top standardized OLS coefficients (full fit)
| feature | coef | target |
| --- | --- | --- |
| charge_duration_s | nan | soh_capacity_retention |
| charge_v_start | nan | soh_capacity_retention |
| charge_v_end | nan | soh_capacity_retention |
| charge_v_min | nan | soh_capacity_retention |
| charge_v_max | nan | soh_capacity_retention |
| charge_v_mean | nan | soh_capacity_retention |
| charge_v_std | nan | soh_capacity_retention |
| charge_dv_dt_mean | nan | soh_capacity_retention |
| charge_dv_dt_std | nan | soh_capacity_retention |
| charge_i_mean | nan | soh_capacity_retention |
| charge_duration_s | nan | soh_energy_retention |
| charge_v_start | nan | soh_energy_retention |
| charge_v_end | nan | soh_energy_retention |
| charge_v_min | nan | soh_energy_retention |
| charge_v_max | nan | soh_energy_retention |
| charge_v_mean | nan | soh_energy_retention |
| charge_v_std | nan | soh_energy_retention |
| charge_dv_dt_mean | nan | soh_energy_retention |
| charge_dv_dt_std | nan | soh_energy_retention |
| charge_i_mean | nan | soh_energy_retention |
| charge_duration_s | nan | soh_vauc_retention |
| charge_v_start | nan | soh_vauc_retention |
| charge_v_end | nan | soh_vauc_retention |
| charge_v_min | nan | soh_vauc_retention |
| charge_v_max | nan | soh_vauc_retention |
| charge_v_mean | nan | soh_vauc_retention |
| charge_v_std | nan | soh_vauc_retention |
| charge_dv_dt_mean | nan | soh_vauc_retention |
| charge_dv_dt_std | nan | soh_vauc_retention |
| charge_i_mean | nan | soh_vauc_retention |
| charge_duration_s | nan | soh_t_v70_retention |
| charge_v_start | nan | soh_t_v70_retention |
| charge_v_end | nan | soh_t_v70_retention |
| charge_v_min | nan | soh_t_v70_retention |
| charge_v_max | nan | soh_t_v70_retention |
| charge_v_mean | nan | soh_t_v70_retention |
| charge_v_std | nan | soh_t_v70_retention |
| charge_dv_dt_mean | nan | soh_t_v70_retention |
| charge_dv_dt_std | nan | soh_t_v70_retention |
| charge_i_mean | nan | soh_t_v70_retention |
| charge_duration_s | nan | soh_t_v90_retention |
| charge_v_start | nan | soh_t_v90_retention |
| charge_v_end | nan | soh_t_v90_retention |
| charge_v_min | nan | soh_t_v90_retention |
| charge_v_max | nan | soh_t_v90_retention |
| charge_v_mean | nan | soh_t_v90_retention |
| charge_v_std | nan | soh_t_v90_retention |
| charge_dv_dt_mean | nan | soh_t_v90_retention |
| charge_dv_dt_std | nan | soh_t_v90_retention |
| charge_i_mean | nan | soh_t_v90_retention |
| charge_duration_s | nan | soh_mean_v_retention |
| charge_v_start | nan | soh_mean_v_retention |
| charge_v_end | nan | soh_mean_v_retention |
| charge_v_min | nan | soh_mean_v_retention |
| charge_v_max | nan | soh_mean_v_retention |
| charge_v_mean | nan | soh_mean_v_retention |
| charge_v_std | nan | soh_mean_v_retention |
| charge_dv_dt_mean | nan | soh_mean_v_retention |
| charge_dv_dt_std | nan | soh_mean_v_retention |
| charge_i_mean | nan | soh_mean_v_retention |
| charge_duration_s | nan | soh_hybrid_cap_energy |
| charge_v_start | nan | soh_hybrid_cap_energy |
| charge_v_end | nan | soh_hybrid_cap_energy |
| charge_v_min | nan | soh_hybrid_cap_energy |
| charge_v_max | nan | soh_hybrid_cap_energy |
| charge_v_mean | nan | soh_hybrid_cap_energy |
| charge_v_std | nan | soh_hybrid_cap_energy |
| charge_dv_dt_mean | nan | soh_hybrid_cap_energy |
| charge_dv_dt_std | nan | soh_hybrid_cap_energy |
| charge_i_mean | nan | soh_hybrid_cap_energy |

## Per-cycle predictions (LOOCV)
| cycle_id | target | set | model | y_true | y_pred |
| --- | --- | --- | --- | --- | --- |
| 1 | soh_capacity_retention | curve_shape | OLS | 0.14207586241250156 | nan |
| 2 | soh_capacity_retention | curve_shape | OLS | 0.14208677377193835 | nan |
| 3 | soh_capacity_retention | curve_shape | OLS | 0.14208155529568597 | nan |
| 4 | soh_capacity_retention | curve_shape | OLS | 0.14208487614421023 | nan |
| 5 | soh_capacity_retention | curve_shape | OLS | 0.14208226690608403 | nan |
| 6 | soh_capacity_retention | curve_shape | OLS | 0.14208345292341412 | nan |
| 7 | soh_capacity_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_capacity_retention | curve_shape | OLS | 0.9976374534784703 | nan |
| 9 | soh_capacity_retention | curve_shape | OLS | 0.9533041256798843 | nan |
| 10 | soh_capacity_retention | curve_shape | OLS | nan | -0.6677941020149307 |
| 1 | soh_capacity_retention | curve_shape | Ridge | 0.14207586241250156 | nan |
| 2 | soh_capacity_retention | curve_shape | Ridge | 0.14208677377193835 | nan |
| 3 | soh_capacity_retention | curve_shape | Ridge | 0.14208155529568597 | nan |
| 4 | soh_capacity_retention | curve_shape | Ridge | 0.14208487614421023 | nan |
| 5 | soh_capacity_retention | curve_shape | Ridge | 0.14208226690608403 | nan |
| 6 | soh_capacity_retention | curve_shape | Ridge | 0.14208345292341412 | nan |
| 7 | soh_capacity_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_capacity_retention | curve_shape | Ridge | 0.9976374534784703 | nan |
| 9 | soh_capacity_retention | curve_shape | Ridge | 0.9533041256798843 | nan |
| 10 | soh_capacity_retention | curve_shape | Ridge | nan | 0.16928106130916423 |
| 1 | soh_energy_retention | curve_shape | OLS | 0.1394190396378339 | nan |
| 2 | soh_energy_retention | curve_shape | OLS | 0.13885682689981682 | nan |
| 3 | soh_energy_retention | curve_shape | OLS | 0.13761123302346476 | nan |
| 4 | soh_energy_retention | curve_shape | OLS | 0.1360233006185852 | nan |
| 5 | soh_energy_retention | curve_shape | OLS | 0.1325940836990704 | nan |
| 6 | soh_energy_retention | curve_shape | OLS | 0.12813828316687975 | nan |
| 7 | soh_energy_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_energy_retention | curve_shape | OLS | 0.9937363928534402 | nan |
| 9 | soh_energy_retention | curve_shape | OLS | 0.9456426892905276 | nan |
| 10 | soh_energy_retention | curve_shape | OLS | nan | -0.664191532569326 |
| 1 | soh_energy_retention | curve_shape | Ridge | 0.1394190396378339 | nan |
| 2 | soh_energy_retention | curve_shape | Ridge | 0.13885682689981682 | nan |
| 3 | soh_energy_retention | curve_shape | Ridge | 0.13761123302346476 | nan |
| 4 | soh_energy_retention | curve_shape | Ridge | 0.1360233006185852 | nan |
| 5 | soh_energy_retention | curve_shape | Ridge | 0.1325940836990704 | nan |
| 6 | soh_energy_retention | curve_shape | Ridge | 0.12813828316687975 | nan |
| 7 | soh_energy_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_energy_retention | curve_shape | Ridge | 0.9937363928534402 | nan |
| 9 | soh_energy_retention | curve_shape | Ridge | 0.9456426892905276 | nan |
| 10 | soh_energy_retention | curve_shape | Ridge | nan | 0.16018646572061343 |
| 1 | soh_vauc_retention | curve_shape | OLS | 0.13942017322228473 | nan |
| 2 | soh_vauc_retention | curve_shape | OLS | 0.13884785471711145 | nan |
| 3 | soh_vauc_retention | curve_shape | OLS | 0.13760899804831464 | nan |
| 4 | soh_vauc_retention | curve_shape | OLS | 0.13601923508308966 | nan |
| 5 | soh_vauc_retention | curve_shape | OLS | 0.13260241256290486 | nan |
| 6 | soh_vauc_retention | curve_shape | OLS | 0.1281474781003247 | nan |
| 7 | soh_vauc_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_vauc_retention | curve_shape | OLS | 0.9937392911607867 | nan |
| 9 | soh_vauc_retention | curve_shape | OLS | 0.9456977532468557 | nan |
| 10 | soh_vauc_retention | curve_shape | OLS | nan | -0.6642013525566159 |
| 1 | soh_vauc_retention | curve_shape | Ridge | 0.13942017322228473 | nan |
| 2 | soh_vauc_retention | curve_shape | Ridge | 0.13884785471711145 | nan |
| 3 | soh_vauc_retention | curve_shape | Ridge | 0.13760899804831464 | nan |
| 4 | soh_vauc_retention | curve_shape | Ridge | 0.13601923508308966 | nan |
| 5 | soh_vauc_retention | curve_shape | Ridge | 0.13260241256290486 | nan |
| 6 | soh_vauc_retention | curve_shape | Ridge | 0.1281474781003247 | nan |
| 7 | soh_vauc_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_vauc_retention | curve_shape | Ridge | 0.9937392911607867 | nan |
| 9 | soh_vauc_retention | curve_shape | Ridge | 0.9456977532468557 | nan |
| 10 | soh_vauc_retention | curve_shape | Ridge | nan | 0.160190962810948 |
| 1 | soh_t_v70_retention | curve_shape | OLS | 0.022786612864941845 | nan |
| 2 | soh_t_v70_retention | curve_shape | OLS | 0.030619511037265606 | nan |
| 3 | soh_t_v70_retention | curve_shape | OLS | 0.04462378352717778 | nan |
| 4 | soh_t_v70_retention | curve_shape | OLS | 0.08402563493947306 | nan |
| 5 | soh_t_v70_retention | curve_shape | OLS | 0.1258010918585331 | nan |
| 6 | soh_t_v70_retention | curve_shape | OLS | 0.10135295513885592 | nan |
| 7 | soh_t_v70_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_t_v70_retention | curve_shape | OLS | 0.9966769522905293 | nan |
| 9 | soh_t_v70_retention | curve_shape | OLS | 0.9539520531687633 | nan |
| 10 | soh_t_v70_retention | curve_shape | OLS | nan | -0.6517109229448522 |
| 1 | soh_t_v70_retention | curve_shape | Ridge | 0.022786612864941845 | nan |
| 2 | soh_t_v70_retention | curve_shape | Ridge | 0.030619511037265606 | nan |
| 3 | soh_t_v70_retention | curve_shape | Ridge | 0.04462378352717778 | nan |
| 4 | soh_t_v70_retention | curve_shape | Ridge | 0.08402563493947306 | nan |
| 5 | soh_t_v70_retention | curve_shape | Ridge | 0.1258010918585331 | nan |
| 6 | soh_t_v70_retention | curve_shape | Ridge | 0.10135295513885592 | nan |
| 7 | soh_t_v70_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_t_v70_retention | curve_shape | Ridge | 0.9966769522905293 | nan |
| 9 | soh_t_v70_retention | curve_shape | Ridge | 0.9539520531687633 | nan |
| 10 | soh_t_v70_retention | curve_shape | Ridge | nan | 0.0723706474848907 |
| 1 | soh_t_v90_retention | curve_shape | OLS | 0.09052132701421801 | nan |
| 2 | soh_t_v90_retention | curve_shape | OLS | 0.1066350710900474 | nan |
| 3 | soh_t_v90_retention | curve_shape | OLS | 0.11800947867298578 | nan |
| 4 | soh_t_v90_retention | curve_shape | OLS | 0.131042654028436 | nan |
| 5 | soh_t_v90_retention | curve_shape | OLS | 0.131042654028436 | nan |
| 6 | soh_t_v90_retention | curve_shape | OLS | 0.10710900473933649 | nan |
| 7 | soh_t_v90_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_t_v90_retention | curve_shape | OLS | 0.9976303317535545 | nan |
| 9 | soh_t_v90_retention | curve_shape | OLS | 0.9537914691943128 | nan |
| 10 | soh_t_v90_retention | curve_shape | OLS | nan | -0.6534333617613093 |
| 1 | soh_t_v90_retention | curve_shape | Ridge | 0.09052132701421801 | nan |
| 2 | soh_t_v90_retention | curve_shape | Ridge | 0.1066350710900474 | nan |
| 3 | soh_t_v90_retention | curve_shape | Ridge | 0.11800947867298578 | nan |
| 4 | soh_t_v90_retention | curve_shape | Ridge | 0.131042654028436 | nan |
| 5 | soh_t_v90_retention | curve_shape | Ridge | 0.131042654028436 | nan |
| 6 | soh_t_v90_retention | curve_shape | Ridge | 0.10710900473933649 | nan |
| 7 | soh_t_v90_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_t_v90_retention | curve_shape | Ridge | 0.9976303317535545 | nan |
| 9 | soh_t_v90_retention | curve_shape | Ridge | 0.9537914691943128 | nan |
| 10 | soh_t_v90_retention | curve_shape | Ridge | nan | 0.14313511303464294 |
| 1 | soh_mean_v_retention | curve_shape | OLS | 0.9814048789775975 | nan |
| 2 | soh_mean_v_retention | curve_shape | OLS | 0.9773748839261253 | nan |
| 3 | soh_mean_v_retention | curve_shape | OLS | 0.9686510456244344 | nan |
| 4 | soh_mean_v_retention | curve_shape | OLS | 0.9574612257193181 | nan |
| 5 | soh_mean_v_retention | curve_shape | OLS | 0.9333579622464236 | nan |
| 6 | soh_mean_v_retention | curve_shape | OLS | 0.9020238485106664 | nan |
| 7 | soh_mean_v_retention | curve_shape | OLS | 1.0 | nan |
| 8 | soh_mean_v_retention | curve_shape | OLS | 0.9960983226934772 | nan |
| 9 | soh_mean_v_retention | curve_shape | OLS | 0.9919675450952354 | nan |
| 10 | soh_mean_v_retention | curve_shape | OLS | nan | -1.068692745665575 |
| 1 | soh_mean_v_retention | curve_shape | Ridge | 0.9814048789775975 | nan |
| 2 | soh_mean_v_retention | curve_shape | Ridge | 0.9773748839261253 | nan |
| 3 | soh_mean_v_retention | curve_shape | Ridge | 0.9686510456244344 | nan |
| 4 | soh_mean_v_retention | curve_shape | Ridge | 0.9574612257193181 | nan |
| 5 | soh_mean_v_retention | curve_shape | Ridge | 0.9333579622464236 | nan |
| 6 | soh_mean_v_retention | curve_shape | Ridge | 0.9020238485106664 | nan |
| 7 | soh_mean_v_retention | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_mean_v_retention | curve_shape | Ridge | 0.9960983226934772 | nan |
| 9 | soh_mean_v_retention | curve_shape | Ridge | 0.9919675450952354 | nan |
| 10 | soh_mean_v_retention | curve_shape | Ridge | nan | 0.9670516937159176 |
| 1 | soh_hybrid_cap_energy | curve_shape | OLS | 0.14074745102516772 | nan |
| 2 | soh_hybrid_cap_energy | curve_shape | OLS | 0.14047180033587758 | nan |
| 3 | soh_hybrid_cap_energy | curve_shape | OLS | 0.13984639415957537 | nan |
| 4 | soh_hybrid_cap_energy | curve_shape | OLS | 0.1390540883813977 | nan |
| 5 | soh_hybrid_cap_energy | curve_shape | OLS | 0.1373381753025772 | nan |
| 6 | soh_hybrid_cap_energy | curve_shape | OLS | 0.13511086804514694 | nan |
| 7 | soh_hybrid_cap_energy | curve_shape | OLS | 1.0 | nan |
| 8 | soh_hybrid_cap_energy | curve_shape | OLS | 0.9956869231659553 | nan |
| 9 | soh_hybrid_cap_energy | curve_shape | OLS | 0.949473407485206 | nan |
| 10 | soh_hybrid_cap_energy | curve_shape | OLS | nan | -0.6659928172921286 |
| 1 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.14074745102516772 | nan |
| 2 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.14047180033587758 | nan |
| 3 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.13984639415957537 | nan |
| 4 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.1390540883813977 | nan |
| 5 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.1373381753025772 | nan |
| 6 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.13511086804514694 | nan |
| 7 | soh_hybrid_cap_energy | curve_shape | Ridge | 1.0 | nan |
| 8 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.9956869231659553 | nan |
| 9 | soh_hybrid_cap_energy | curve_shape | Ridge | 0.949473407485206 | nan |
| 10 | soh_hybrid_cap_energy | curve_shape | Ridge | nan | 0.164733763514859 |

## Notes
- Small N=6; treat metrics as directional only.
- Curve features use the step_id with the most records per cycle and step type.
- Tree model runs only if scikit-learn is available.