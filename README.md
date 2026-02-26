# IEEE SOH – Delivery Package

## What to open first
- `reports/soh_baseline_results.md`
- `reports/soh_definition_note.md`
- `reports/figures/soh_baseline_fits.svg`
- `reports/figures/overlay_charge_voltage_time.png`
- `reports/figures/overlay_discharge_voltage_time.png`

## Clean data outputs
- `data_clean/records_clean.csv`  (record-level)
- `data_clean/steps_clean.csv`    (step-level summary)
- `data_clean/cycles_clean.csv`   (cycle-level features, preliminary)
- `data_clean/soh_feature_table.csv` (engineered features + SOH targets)

## Scripts
- `scripts/build_soh_features_and_baselines.py`
- `scripts/cluster_cycles_unsupervised.py`

## Notes
- Some datasets use sign convention: discharge capacity/energy can be negative (needs normalization for efficiencies).
- Cycle 10 lacks a discharge step, so discharge-related fields are NaN in `cycles_clean.csv` and derived targets.
- SOH baseline is defined using cycle 7 (steady state after activation).

## Inventory
- reports copied: md/html = 13
- figures copied: png = 26
- data_clean copied: [('records_clean.csv', True), ('steps_clean.csv', True), ('cycles_clean.csv', True)]
