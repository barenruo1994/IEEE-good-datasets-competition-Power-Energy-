"""
Unsupervised clustering of cycles using cycle-, step-, and record-derived features.
Inputs are local CSVs in data_clean/ and outputs a markdown report in reports/.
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
REPORT = ROOT / "reports" / "cluster_cycles_unsupervised.md"
RECORDS = ROOT / "data_clean" / "records_clean.csv"

CHARGE = "恒流充电"
DISCHARGE = "恒流放电"
REST = "搁置"


def to_markdown_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    rows = df.values.tolist()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = []
    for row in rows:
        body.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join([header, sep] + body)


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


def standardize(X: np.ndarray):
    # Z-score standardization
    mu = np.nanmean(X, axis=0)
    sigma = np.nanstd(X, axis=0)
    sigma[sigma == 0] = 1.0
    Xz = (X - mu) / sigma
    return Xz, mu, sigma


def fill_missing_with_median(X: np.ndarray):
    col_median = np.nanmedian(X, axis=0)
    col_median = np.where(np.isnan(col_median), 0.0, col_median)
    inds = np.where(np.isnan(X))
    X[inds] = np.take(col_median, inds[1])
    return X


def select_main_step_ids(records: pd.DataFrame):
    # Choose step with the most records per cycle/step_type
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
    # Curve-shape descriptors for a single step segment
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


def pca_2d(X: np.ndarray):
    Xc = X - X.mean(axis=0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    Z = Xc @ Vt[:2].T
    return Z, S, Vt


def kmeans(X, k, n_init=20, max_iter=200, random_state=0):
    # Minimal k-means implementation (kmeans++ init)
    rng = np.random.default_rng(random_state)
    best_inertia = None
    best_labels = None
    best_centers = None

    n = X.shape[0]

    for _ in range(n_init):
        # kmeans++ init
        centers = np.empty((k, X.shape[1]), dtype=float)
        idx = rng.integers(0, n)
        centers[0] = X[idx]
        d2 = np.full(n, np.inf)
        for i in range(1, k):
            d2 = np.minimum(d2, np.sum((X - centers[i - 1]) ** 2, axis=1))
            probs = d2 / d2.sum()
            centers[i] = X[rng.choice(n, p=probs)]

        for _ in range(max_iter):
            dists = np.sum((X[:, None, :] - centers[None, :, :]) ** 2, axis=2)
            labels = np.argmin(dists, axis=1)
            new_centers = np.vstack([
                X[labels == j].mean(axis=0) if np.any(labels == j) else centers[j]
                for j in range(k)
            ])
            if np.allclose(new_centers, centers):
                break
            centers = new_centers

        inertia = float(np.sum((X - centers[labels]) ** 2))
        if best_inertia is None or inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels.copy()
            best_centers = centers.copy()

    return best_labels, best_centers, best_inertia


def silhouette_score(X, labels):
    # Simple silhouette score for small-N clustering
    n = X.shape[0]
    if len(set(labels)) == 1 or n <= 2:
        return float("nan")
    dists = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2))
    sil = []
    for i in range(n):
        same = labels == labels[i]
        other = labels != labels[i]
        a = dists[i, same].mean() if same.sum() > 1 else 0.0
        b = min(dists[i, labels == l].mean() for l in set(labels) if l != labels[i])
        sil.append((b - a) / max(a, b))
    return float(np.mean(sil))


def main():
    cycles = pd.read_csv(CYCLES)
    steps = pd.read_csv(STEPS)
    records = pd.read_csv(RECORDS)

    step_agg = aggregate_steps(steps)
    curve = build_curve_features(records, cycles["cycle_id"])
    df = cycles.merge(step_agg, on="cycle_id", how="left").merge(curve, on="cycle_id", how="left")

    drop_patterns = (
        "steps_n",
        "records_n",
        "points",
        "record_id",
    )
    drop_exact = {"rest_duration_s_sum"}
    feature_cols = [
        c
        for c in df.columns
        if c != "cycle_id" and c not in drop_exact and not any(p in c for p in drop_patterns)
    ]
    X = df[feature_cols].to_numpy(dtype=float)

    # Fill missing with column medians
    X = fill_missing_with_median(X)

    Xz, mu, sigma = standardize(X)

    pca_coords, S, Vt = pca_2d(Xz)
    pca_df = pd.DataFrame(
        {
            "cycle_id": df["cycle_id"].values,
            "pc1": pca_coords[:, 0],
            "pc2": pca_coords[:, 1],
        }
    )

    cluster_results = []
    assignments = []
    for k in [2, 3, 4]:
        labels, centers, inertia = kmeans(Xz, k=k, n_init=30, max_iter=300, random_state=0)
        sil = silhouette_score(Xz, labels)
        cluster_results.append({"k": k, "inertia": inertia, "silhouette": sil})
        assign = pd.DataFrame(
            {
                "cycle_id": df["cycle_id"].values,
                "k": k,
                "cluster": labels,
            }
        )
        assignments.append(assign)

    results_df = pd.DataFrame(cluster_results)
    assign_df = pd.concat(assignments, ignore_index=True)

    # Feature influence for best k (by silhouette)
    best_row = results_df.sort_values("silhouette", ascending=False).iloc[0]
    best_k = int(best_row["k"])
    labels, centers, inertia = kmeans(Xz, k=best_k, n_init=50, max_iter=400, random_state=0)

    # Between-cluster variance ratio per feature
    overall_mean = Xz.mean(axis=0)
    between = np.zeros(Xz.shape[1], dtype=float)
    within = np.zeros(Xz.shape[1], dtype=float)
    for c in range(best_k):
        mask = labels == c
        if not np.any(mask):
            continue
        n_c = mask.sum()
        mean_c = Xz[mask].mean(axis=0)
        between += n_c * (mean_c - overall_mean) ** 2
        within += ((Xz[mask] - mean_c) ** 2).sum(axis=0)
    total = between + within
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(total > 0, between / total, 0.0)

    influence_df = pd.DataFrame(
        {
            "feature": feature_cols,
            "between_total_ratio": ratio,
        }
    ).sort_values("between_total_ratio", ascending=False)

    # Influence without charge/current-related features
    def is_charge_or_current(feat: str) -> bool:
        if "charge_" in feat:
            return True
        if "current" in feat or "_i_" in feat:
            return True
        return False

    mask = [not is_charge_or_current(f) for f in feature_cols]
    feature_cols_nc = [f for f, keep in zip(feature_cols, mask) if keep]
    Xz_nc = Xz[:, mask]
    overall_mean_nc = Xz_nc.mean(axis=0)
    between_nc = np.zeros(Xz_nc.shape[1], dtype=float)
    within_nc = np.zeros(Xz_nc.shape[1], dtype=float)
    for c in range(best_k):
        m = labels == c
        if not np.any(m):
            continue
        n_c = m.sum()
        mean_c = Xz_nc[m].mean(axis=0)
        between_nc += n_c * (mean_c - overall_mean_nc) ** 2
        within_nc += ((Xz_nc[m] - mean_c) ** 2).sum(axis=0)
    total_nc = between_nc + within_nc
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_nc = np.where(total_nc > 0, between_nc / total_nc, 0.0)

    influence_nc_df = pd.DataFrame(
        {
            "feature": feature_cols_nc,
            "between_total_ratio": ratio_nc,
        }
    ).sort_values("between_total_ratio", ascending=False)

    # Steady-state clustering (cycles >= 7)
    steady_df = df[df["cycle_id"] >= 7].copy()
    steady_X = steady_df[feature_cols].to_numpy(dtype=float)
    steady_X = fill_missing_with_median(steady_X)
    steady_Xz, _, _ = standardize(steady_X)

    steady_cluster_results = []
    steady_assignments = []
    for k in [2, 3]:
        if steady_Xz.shape[0] < k:
            continue
        labels_s, centers_s, inertia_s = kmeans(steady_Xz, k=k, n_init=30, max_iter=300, random_state=0)
        sil_s = silhouette_score(steady_Xz, labels_s)
        steady_cluster_results.append({"k": k, "inertia": inertia_s, "silhouette": sil_s})
        steady_assignments.append(
            pd.DataFrame(
                {
                    "cycle_id": steady_df["cycle_id"].values,
                    "k": k,
                    "cluster": labels_s,
                }
            )
        )
    steady_results_df = pd.DataFrame(steady_cluster_results)
    steady_assign_df = pd.concat(steady_assignments, ignore_index=True)

    lines = []
    lines.append("# Unsupervised Clustering — Cycle-Level Aggregates (stage-aware)")
    lines.append("")
    lines.append("## Data")
    lines.append("- source: data_clean/cycles_clean.csv")
    lines.append("- source: data_clean/steps_clean.csv")
    lines.append("")
    lines.append("## Features")
    lines.append("- cycles_clean: numeric columns, excluding count/record artifacts")
    lines.append("- steps_clean: per-cycle aggregates, excluding *_steps_n, *_records_n_sum, record_id, *points, rest_duration_s_sum")
    lines.append("- records_clean: curve-shape features from main charge/discharge steps")
    lines.append("")
    lines.append("## Target: none (unsupervised)")
    lines.append("")
    lines.append("## PCA (2D) coordinates — all cycles")
    lines.append(to_markdown_table(pca_df))
    lines.append("")
    lines.append("## K-means clustering results — all cycles")
    lines.append(to_markdown_table(results_df))
    lines.append("")

    lines.append(f"## Most influential features (k={best_k}, all cycles)")
    lines.append("Method: between-cluster variance ratio per feature (higher = more cluster-separating).")
    lines.append(to_markdown_table(influence_df.head(15)))
    lines.append("")
    lines.append(f"## Most influential features without charge/current (k={best_k}, all cycles)")
    lines.append("Filter: removed features with 'charge_' or current-related terms; highlights discharge/other features.")
    lines.append(to_markdown_table(influence_nc_df.head(15)))
    lines.append("")
    lines.append("## Cluster assignments — all cycles")
    lines.append(to_markdown_table(assign_df))
    lines.append("")
    lines.append("## K-means clustering results — steady cycles (>=7)")
    lines.append(to_markdown_table(steady_results_df))
    lines.append("")
    lines.append("## Cluster assignments — steady cycles (>=7)")
    lines.append(to_markdown_table(steady_assign_df))
    lines.append("")
    lines.append("## Notes")
    lines.append("- Features are standardized (z-score) after median imputation of missing values.")
    lines.append("- K-means uses kmeans++ init, 30 restarts.")

    REPORT.write_text("\n".join(lines))
    print(f"Wrote {REPORT}")


if __name__ == "__main__":
    main()
