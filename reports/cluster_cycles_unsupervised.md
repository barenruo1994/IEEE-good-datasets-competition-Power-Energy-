# Unsupervised Clustering — Cycle-Level Aggregates (stage-aware)

## Data
- source: data_clean/cycles_clean.csv
- source: data_clean/steps_clean.csv

## Features
- cycles_clean: numeric columns, excluding count/record artifacts
- steps_clean: per-cycle aggregates, excluding *_steps_n, *_records_n_sum, record_id, *points, rest_duration_s_sum
- records_clean: curve-shape features from main charge/discharge steps

## Target: none (unsupervised)

## PCA (2D) coordinates — all cycles
| cycle_id | pc1 | pc2 |
| --- | --- | --- |
| 1.0 | -4.125810058964015 | 13.693851230105418 |
| 2.0 | -4.919915645460747 | -1.6041240305097608 |
| 3.0 | -4.907093963333775 | -1.6863089063747834 |
| 4.0 | -5.300786124074691 | -1.9606188321082445 |
| 5.0 | -5.741798521838625 | -2.900954338874665 |
| 6.0 | -6.736277111990823 | -1.9798555842479428 |
| 7.0 | 10.758510082885945 | -0.265663409200643 |
| 8.0 | 11.705489440243891 | -0.6680597035171832 |
| 9.0 | 12.593830740851022 | 0.11814893570649695 |
| 10.0 | -3.326148838318179 | -2.746415360978691 |

## K-means clustering results — all cycles
| k | inertia | silhouette |
| --- | --- | --- |
| 2.0 | 383.66920211704723 | 0.6261420506231719 |
| 3.0 | 167.50331957710733 | 0.7263761761022556 |
| 4.0 | 98.1920404583328 | 0.6704081467519125 |

## Most influential features (k=3, all cycles)
Method: between-cluster variance ratio per feature (higher = more cluster-separating).
| feature | between_total_ratio |
| --- | --- |
| charge_i_mean_ma | 0.9999999955153722 |
| charge_i_mean | 0.9999999955153722 |
| charge_current_min_mean | 0.9999997757429373 |
| charge_current_max_mean | 0.9999994957299467 |
| discharge_t_top20drop_s | 0.9998424268685667 |
| charge_dv_dt_std | 0.9995183062827138 |
| discharge_duration_s_y | 0.9990724513081759 |
| discharge_duration_s_x | 0.9990724513081759 |
| discharge_duration_s_max | 0.9990724513081759 |
| discharge_cap_end_mah | 0.9990704150840951 |
| discharge_t_top30drop_s | 0.9990549587333458 |
| discharge_auc_vt | 0.9987613226122578 |
| discharge_eng_end_mwh | 0.9987585968783526 |
| discharge_t_v90_s | 0.9986952596647404 |
| cycle_total_duration_s | 0.9981548133518666 |

## Most influential features without charge/current (k=3, all cycles)
Filter: removed features with 'charge_' or current-related terms; highlights discharge/other features.
| feature | between_total_ratio |
| --- | --- |
| cycle_total_duration_s | 0.9981548133518666 |
| coulombic_efficiency_pct | 0.9748303326407288 |
| energy_efficiency_pct | 0.9735401687847919 |
| dcir_median_mohm | 0.0 |
| rest_duration_s_max | 0.0 |
| rest_time_non_monotonic_sum | 0.0 |
| rest_voltage_min | 0.0 |
| rest_voltage_max | 0.0 |
| rest_voltage_mean | 0.0 |
| rest_temp_mean | 0.0 |
| rest_dcir_mean | 0.0 |
| rest_cap_delta_mah_sum | 0.0 |
| rest_energy_delta_mwh_sum | 0.0 |

## Cluster assignments — all cycles
| cycle_id | k | cluster |
| --- | --- | --- |
| 1 | 2 | 1 |
| 2 | 2 | 1 |
| 3 | 2 | 1 |
| 4 | 2 | 1 |
| 5 | 2 | 1 |
| 6 | 2 | 1 |
| 7 | 2 | 0 |
| 8 | 2 | 0 |
| 9 | 2 | 0 |
| 10 | 2 | 1 |
| 1 | 3 | 2 |
| 2 | 3 | 1 |
| 3 | 3 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 1 |
| 6 | 3 | 1 |
| 7 | 3 | 0 |
| 8 | 3 | 0 |
| 9 | 3 | 0 |
| 10 | 3 | 1 |
| 1 | 4 | 0 |
| 2 | 4 | 3 |
| 3 | 4 | 3 |
| 4 | 4 | 3 |
| 5 | 4 | 2 |
| 6 | 4 | 2 |
| 7 | 4 | 1 |
| 8 | 4 | 1 |
| 9 | 4 | 1 |
| 10 | 4 | 3 |

## K-means clustering results — steady cycles (>=7)
| k | inertia | silhouette |
| --- | --- | --- |
| 2.0 | 190.9203080125096 | 0.5984001772219931 |
| 3.0 | 54.49969783792905 | 0.8235649277807463 |

## Cluster assignments — steady cycles (>=7)
| cycle_id | k | cluster |
| --- | --- | --- |
| 7 | 2 | 1 |
| 8 | 2 | 1 |
| 9 | 2 | 0 |
| 10 | 2 | 1 |
| 7 | 3 | 1 |
| 8 | 3 | 1 |
| 9 | 3 | 0 |
| 10 | 3 | 2 |

## Notes
- Features are standardized (z-score) after median imputation of missing values.
- K-means uses kmeans++ init, 30 restarts.