"""
Builds a cycle-level SOH feature table and baseline models.
Inputs are local CSVs in data_clean/ and outputs reports/ + data_clean/ artifacts.
No private or user-specific data are embedded in this script.
"""
import math
import numpy as np
import pandas as pd
from pathlib import Path

# Project root for local, relative data paths
ROOT = Path(__file__).resolve().parents[1]
CYCLES = ROOT / "data_clean" / "cycles_clean.csv"
STEPS = ROOT / "data_clean" / "steps_clean.csv"
RECORDS = ROOT / "data_clean" / "records_clean.csv"
OUT_TABLE = ROOT / "data_clean" / "soh_feature_table.csv"
NOTE = ROOT / "reports" / "soh_definition_note.md"
REPORT = ROOT / "reports" / "soh_baseline_results.md"
FIG_DIR = ROOT / "reports" / "figures"

CHARGE = "恒流充电"
DISCHARGE = "恒流放电"
REST = "搁置"

BASELINE_CYCLE = 7
STEADY_MIN_CYCLE = 7


def to_markdown_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    rows = df.values.tolist()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = []
    for row in rows:
        body.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join([header, sep] + body)


def fill_missing_with_median(df: pd.DataFrame) -> pd.DataFrame:
    med = df.median(axis=0, skipna=True)
    return df.fillna(med)


def aggregate_steps(steps: pd.DataFrame) -> pd.DataFrame:
    # Summarize steps by type for each cycle
    steps = steps.copy()

    def agg_block(df, prefix):
        out = {}
        out[f"{prefix}_steps_n"] = len(df)
        out[f"{prefix}_records_n_sum"] = df["records_n"].sum()
        out[f"{prefix}_duration_s_sum"] = df["duration_s"].sum()
        out[f"{prefix}_duration_s_max"] = df["duration_s"].max()
        out[f"{prefix}_time_non_monotonic_sum"] = df["time_non_monotonic"].sum()
        out[f"{prefix}_voltage_min"] = df["voltage_min"].min()
        out[f"{prefix}_voltage_max"] = df["voltage_max"].max()
        out[f"{prefix}_voltage_mean"] = df["voltage_mean"].mean()
        out[f"{prefix}_current_min_mean"] = df["current_min"].mean()
        out[f"{prefix}_current_max_mean"] = df["current_max"].mean()
        out[f"{prefix}_temp_mean"] = df["temp_mean"].mean()
        out[f"{prefix}_dcir_mean"] = df["dcir_mean"].mean()
        out[f"{prefix}_cap_delta_mah_sum"] = df["cap_delta_mah"].sum()
        out[f"{prefix}_energy_delta_mwh_sum"] = df["energy_delta_mwh"].sum()
        return out

    rows = []
    for cyc, g in steps.groupby("cycle_id"):
        row = {"cycle_id": cyc}
        row.update(agg_block(g[g["step_type"] == CHARGE], "charge"))
        row.update(agg_block(g[g["step_type"] == DISCHARGE], "discharge"))
        row.update(agg_block(g[g["step_type"] == REST], "rest"))
        rows.append(row)

    return pd.DataFrame(rows)


def select_main_step_ids(records: pd.DataFrame):
    counts = (
        records.groupby(["cycle_id", "step_type", "step_id"], as_index=False)
        .size()
        .rename(columns={"size": "n"})
    )
    idx = counts.sort_values(["cycle_id", "step_type", "n"], ascending=[True, True, False])
    main = idx.drop_duplicates(["cycle_id", "step_type"], keep="first")
    return main.set_index(["cycle_id", "step_type"])["step_id"].to_dict()


def linear_slope(x, y):
    if len(x) < 2:
        return float("nan")
    if np.nanmax(x) == np.nanmin(x):
        return float("nan")
    coeff = np.polyfit(x, y, 1)
    return float(coeff[0])


def time_to_progress(t, v, progress=0.9):
    if len(t) < 2:
        return float("nan")
    v0 = v[0]
    v1 = v[-1]
    dv = v1 - v0
    if dv == 0:
        return float("nan")
    prog = (v - v0) / dv
    idx = np.where(prog >= progress)[0]
    if len(idx) == 0:
        return float("nan")
    return float(t[idx[0]] - t[0])


def plateau_time_top_drop(t, v, top_frac=0.2):
    if len(t) < 2:
        return float("nan")
    v0 = v[0]
    v1 = v[-1]
    dv = v1 - v0
    if dv == 0:
        return float("nan")
    if dv < 0:
        threshold = v0 - top_frac * abs(dv)
        mask = v >= threshold
    else:
        threshold = v0 + top_frac * abs(dv)
        mask = v <= threshold
    if not mask.any():
        return 0.0
    t0 = t[0]
    return float(t[mask][-1] - t0)


def quantile_slope(t, v, q=0.5, window_frac=0.1):
    if len(t) < 3:
        return float("nan")
    t0 = t[0]
    t1 = t[-1]
    dur = t1 - t0
    if dur <= 0:
        return float("nan")
    center = t0 + q * dur
    half = 0.5 * window_frac * dur
    mask = (t >= center - half) & (t <= center + half)
    if mask.sum() < 2:
        return float("nan")
    return linear_slope(t[mask], v[mask])


def quantiles(x, qs):
    if len(x) == 0:
        return {q: float("nan") for q in qs}
    return {q: float(np.nanquantile(x, q)) for q in qs}


def area_under_curve(t, v):
    if len(t) < 2:
        return float("nan")
    return float(np.trapezoid(v, t))


def step_curve_features(step_df: pd.DataFrame, prefix: str) -> dict:
    if step_df.empty:
        return {f"{prefix}_{k}": float("nan") for k in [
            "duration_s","v_start","v_end","v_min","v_max","v_mean","v_std",
            "dv_dt_mean","dv_dt_std","i_mean","i_std","temp_mean","temp_std",
            "slope_v","slope_v_q10","slope_v_q50","slope_v_q90",
            "dv_dt_q10","dv_dt_q50","dv_dt_q90",
            "t_v50_s","t_v70_s","t_v90_s",
            "auc_vt","auc_vt_norm",
            "t_top10drop_s","t_top20drop_s","t_top30drop_s",
            "t_top10drop_frac","t_top20drop_frac","t_top30drop_frac",
        ]}

    d = step_df.sort_values("record_time_s")
    t = d["record_time_s"].to_numpy()
    v = d["voltage_v"].to_numpy()
    dv_dt = d["dv_dt"].to_numpy()
    i = d["current_ma"].to_numpy()
    temp = d["temp_c"].to_numpy()

    duration = float(t[-1] - t[0]) if len(t) > 1 else 0.0
    feats = {
        f"{prefix}_duration_s": duration,
        f"{prefix}_v_start": float(v[0]),
        f"{prefix}_v_end": float(v[-1]),
        f"{prefix}_v_min": float(np.nanmin(v)),
        f"{prefix}_v_max": float(np.nanmax(v)),
        f"{prefix}_v_mean": float(np.nanmean(v)),
        f"{prefix}_v_std": float(np.nanstd(v)),
        f"{prefix}_dv_dt_mean": float(np.nanmean(dv_dt)),
        f"{prefix}_dv_dt_std": float(np.nanstd(dv_dt)),
        f"{prefix}_i_mean": float(np.nanmean(i)),
        f"{prefix}_i_std": float(np.nanstd(i)),
        f"{prefix}_temp_mean": float(np.nanmean(temp)),
        f"{prefix}_temp_std": float(np.nanstd(temp)),
        f"{prefix}_slope_v": linear_slope(t, v),
        f"{prefix}_slope_v_q10": quantile_slope(t, v, q=0.1),
        f"{prefix}_slope_v_q50": quantile_slope(t, v, q=0.5),
        f"{prefix}_slope_v_q90": quantile_slope(t, v, q=0.9),
        f"{prefix}_t_v50_s": time_to_progress(t, v, progress=0.5),
        f"{prefix}_t_v70_s": time_to_progress(t, v, progress=0.7),
        f"{prefix}_t_v90_s": time_to_progress(t, v, progress=0.9),
        f"{prefix}_auc_vt": area_under_curve(t, v),
        f"{prefix}_auc_vt_norm": area_under_curve(t, v) / duration if duration > 0 else float("nan"),
    }
    dv_q = quantiles(dv_dt, [0.1, 0.5, 0.9])
    feats[f"{prefix}_dv_dt_q10"] = dv_q[0.1]
    feats[f"{prefix}_dv_dt_q50"] = dv_q[0.5]
    feats[f"{prefix}_dv_dt_q90"] = dv_q[0.9]
    for frac in [0.1, 0.2, 0.3]:
        t_top = plateau_time_top_drop(t, v, top_frac=frac)
        pct = int(frac * 100)
        feats[f"{prefix}_t_top{pct}drop_s"] = t_top
        feats[f"{prefix}_t_top{pct}drop_frac"] = t_top / duration if duration > 0 else float("nan")
    return feats


def build_curve_features(records: pd.DataFrame, cycles: pd.Series) -> pd.DataFrame:
    # Aggregate record-level curves into cycle-level features
    records = records[records["cycle_id"].isin(cycles)].copy()
    main_steps = select_main_step_ids(records)
    rows = []
    for cyc in sorted(records["cycle_id"].unique()):
        row = {"cycle_id": cyc}
        for step_type, prefix in [(CHARGE, "charge"), (DISCHARGE, "discharge")]:
            step_id = main_steps.get((cyc, step_type))
            if step_id is None:
                feats = step_curve_features(pd.DataFrame(), prefix)
            else:
                step_df = records[(records["cycle_id"] == cyc) & (records["step_id"] == step_id)]
                feats = step_curve_features(step_df, prefix)
            row.update(feats)
        rows.append(row)
    return pd.DataFrame(rows)


def make_soh_targets(df: pd.DataFrame, baseline_cycle: int):
    # Construct multiple SOH proxies normalized to a steady reference cycle
    b = df.loc[df["cycle_id"] == baseline_cycle]
    if b.empty:
        raise ValueError(f"Baseline cycle {baseline_cycle} not found")
    b = b.iloc[0]
    targets = {}
    targets["soh_capacity_retention"] = df["discharge_cap_end_mah_abs"] / b["discharge_cap_end_mah_abs"]
    targets["soh_energy_retention"] = df["discharge_eng_end_mwh_abs"] / b["discharge_eng_end_mwh_abs"]
    targets["soh_vauc_retention"] = df["discharge_auc_vt"] / b["discharge_auc_vt"]
    targets["soh_t_v70_retention"] = df["discharge_t_v70_s"] / b["discharge_t_v70_s"]
    targets["soh_t_v90_retention"] = df["discharge_t_v90_s"] / b["discharge_t_v90_s"]
    targets["soh_mean_v_retention"] = df["discharge_v_mean"] / b["discharge_v_mean"]
    targets["soh_hybrid_cap_energy"] = 0.5 * targets["soh_capacity_retention"] + 0.5 * targets["soh_energy_retention"]
    return pd.DataFrame(targets)


def add_delta_and_rolling(df: pd.DataFrame, exclude_cols):
    # Degradation-aware features: first differences and short rolling stats
    out = df.copy()
    num_cols = [c for c in df.columns if c not in exclude_cols and pd.api.types.is_numeric_dtype(df[c])]
    out = out.sort_values("cycle_id").reset_index(drop=True)
    for c in num_cols:
        out[f"{c}_delta"] = out[c].diff()
        out[f"{c}_roll3_mean"] = out[c].rolling(window=3, min_periods=1).mean()
        out[f"{c}_roll3_std"] = out[c].rolling(window=3, min_periods=1).std(ddof=0)
    return out


def fit_linear(x, y):
    # Linear baseline: y = a + b * cycle
    A = np.c_[np.ones_like(x), x]
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    yhat = A @ beta
    return beta, yhat


def fit_exponential(x, y):
    # Exponential baseline: y = a * exp(b * cycle)
    # Fit y = a * exp(b * x). Use log transform; require y > 0
    y = np.clip(y, 1e-8, None)
    logy = np.log(y)
    A = np.c_[np.ones_like(x), x]
    beta, *_ = np.linalg.lstsq(A, logy, rcond=None)
    logyhat = A @ beta
    yhat = np.exp(logyhat)
    return beta, yhat


def rmse(y, yhat):
    return float(np.sqrt(np.mean((y - yhat) ** 2)))


def main():
    cycles = pd.read_csv(CYCLES)
    steps = pd.read_csv(STEPS)
    records = pd.read_csv(RECORDS)

    step_agg = aggregate_steps(steps)
    curve = build_curve_features(records, cycles["cycle_id"])
    df = cycles.merge(step_agg, on="cycle_id", how="left").merge(curve, on="cycle_id", how="left")

    # Core corrections
    df["discharge_cap_end_mah_abs"] = df["discharge_cap_end_mah"].abs()
    df["discharge_eng_end_mwh_abs"] = df["discharge_eng_end_mwh"].abs()

    # Stage label
    df["stage"] = np.where(df["cycle_id"] < STEADY_MIN_CYCLE, "activation", "steady")

    # SOH targets
    targets_df = make_soh_targets(df, BASELINE_CYCLE)
    df = pd.concat([df, targets_df], axis=1)

    # Delta + rolling features
    df = add_delta_and_rolling(df, exclude_cols={"cycle_id"})

    # Save feature table
    df.to_csv(OUT_TABLE, index=False)

    # Notes
    note_lines = []
    note_lines.append("# SOH Definition Note — Fe–Cr Flow Battery")
    note_lines.append("")
    note_lines.append("## Definition")
    note_lines.append("SOH_k = Net_Discharge_Capacity_k / Reference_Capacity")
    note_lines.append("")
    note_lines.append("## Reference")
    note_lines.append(f"- Reference cycle: {BASELINE_CYCLE} (steady-state after activation)")
    note_lines.append("- Activation cycles: 1–6 (SOH undefined or used only for staging)")
    note_lines.append("")
    note_lines.append("## Targets Included")
    note_lines.append("- soh_capacity_retention")
    note_lines.append("- soh_energy_retention")
    note_lines.append("- soh_vauc_retention")
    note_lines.append("- soh_t_v70_retention")
    note_lines.append("- soh_t_v90_retention")
    note_lines.append("- soh_mean_v_retention")
    note_lines.append("- soh_hybrid_cap_energy")
    NOTE.write_text("\n".join(note_lines))

    # Baseline modeling on steady cycles only
    steady = df[df["cycle_id"] >= STEADY_MIN_CYCLE].copy()
    y_all = steady["soh_capacity_retention"].to_numpy(dtype=float)
    x_all = steady["cycle_id"].to_numpy(dtype=float)
    mask = np.isfinite(y_all)
    x = x_all[mask]
    y = y_all[mask]

    lin_beta, yhat_lin = fit_linear(x, y)
    exp_beta, yhat_exp = fit_exponential(x, y)

    metrics_df = pd.DataFrame(
        [
            {"model": "linear", "rmse": rmse(y, yhat_lin)},
            {"model": "exponential", "rmse": rmse(y, yhat_exp)},
        ]
    )

    pred_df = pd.DataFrame(
        {
            "cycle_id": x,
            "soh_true": y,
            "soh_linear": yhat_lin,
            "soh_exponential": yhat_exp,
        }
    )

    # Plots (optional)
    plot_notes = []
    try:
        import matplotlib.pyplot as plt

        FIG_DIR.mkdir(parents=True, exist_ok=True)
        plt.figure(figsize=(6, 4))
        plt.plot(x, y, "o", label="SOH (capacity retention)")
        plt.plot(x, yhat_lin, "-", label="Linear fit")
        plt.plot(x, yhat_exp, "--", label="Exponential fit")
        plt.xlabel("Cycle")
        plt.ylabel("SOH")
        plt.title("SOH Baseline Models (steady cycles)")
        plt.legend()
        fig_path = FIG_DIR / "soh_baseline_fits.png"
        plt.tight_layout()
        plt.savefig(fig_path, dpi=150)
        plt.close()
        plot_notes.append(f"- Plot saved: {fig_path}")
    except Exception as e:
        # Fallback: write a simple SVG plot
        try:
            FIG_DIR.mkdir(parents=True, exist_ok=True)
            svg_path = FIG_DIR / "soh_baseline_fits.svg"
            width, height, pad = 640, 420, 50
            xmin, xmax = float(x.min()), float(x.max())
            ymin = float(min(y.min(), yhat_lin.min(), yhat_exp.min()))
            ymax = float(max(y.max(), yhat_lin.max(), yhat_exp.max()))
            if ymax == ymin:
                ymax = ymin + 1.0

            def sx(v):
                return pad + (v - xmin) / (xmax - xmin) * (width - 2 * pad) if xmax > xmin else width / 2

            def sy(v):
                return height - pad - (v - ymin) / (ymax - ymin) * (height - 2 * pad)

            def polyline(xs, ys, color):
                pts = " ".join(f"{sx(xv):.1f},{sy(yv):.1f}" for xv, yv in zip(xs, ys))
                return f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{pts}" />'

            def circles(xs, ys, color):
                return "\n".join(
                    f'<circle cx="{sx(xv):.1f}" cy="{sy(yv):.1f}" r="3" fill="{color}" />'
                    for xv, yv in zip(xs, ys)
                )

            svg = []
            svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">')
            svg.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="white" stroke="none"/>')
            svg.append(f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{height-pad}" stroke="#333"/>')
            svg.append(f'<line x1="{pad}" y1="{height-pad}" x2="{width-pad}" y2="{height-pad}" stroke="#333"/>')
            svg.append(polyline(x, yhat_lin, "#1f77b4"))
            svg.append(polyline(x, yhat_exp, "#ff7f0e"))
            svg.append(circles(x, y, "#2ca02c"))
            svg.append("</svg>")
            svg_path.write_text("\n".join(svg))
            plot_notes.append(f"- Plot saved (SVG fallback): {svg_path}")
        except Exception as e2:
            plot_notes.append(f"- Plot skipped (no matplotlib, SVG fallback failed): {e2}")

    # Report
    lines = []
    lines.append("# SOH Baseline Results")
    lines.append("")
    lines.append(f"Baseline cycle: {BASELINE_CYCLE}")
    lines.append(f"Modeling cycles: {STEADY_MIN_CYCLE}+ (steady stage)")
    lines.append("")
    lines.append("## Metrics")
    lines.append(to_markdown_table(metrics_df))
    lines.append("")
    lines.append("## Predictions")
    lines.append(to_markdown_table(pred_df))
    lines.append("")
    lines.append("## Plots")
    lines.extend(plot_notes)

    REPORT.write_text("\n".join(lines))

    print(f"Wrote {OUT_TABLE}")
    print(f"Wrote {NOTE}")
    print(f"Wrote {REPORT}")

if __name__ == "__main__":
    main()
