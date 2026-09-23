from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, Mapping

import numpy as np
import pandas as pd
import patsy

WEBB_WEIGHTS = np.array(
    [-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)]
)


@dataclass
class LinearResult:
    estimate: float
    clustered_se: float
    t_stat: float
    nobs: int
    nclusters: int
    formula: str


def design_matrices(formula: str, data: pd.DataFrame):
    ydf, xdf = patsy.dmatrices(formula, data, return_type="dataframe")
    return ydf.iloc[:, 0].to_numpy(), xdf.to_numpy(), list(xdf.columns)


def _cluster_se_contrast(y, X, clusters, contrast, beta=None):
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    if beta is None:
        beta = xtx_inv @ (X.T @ y)
    resid = y - X @ beta
    unique = np.unique(clusters)
    a = xtx_inv @ contrast
    meat = 0.0
    for g in unique:
        idx = clusters == g
        score = X[idx].T @ resid[idx]
        meat += float(a @ score) ** 2
    correction = (len(unique) / (len(unique) - 1.0)) * ((n - 1.0) / (n - k))
    return math.sqrt(correction * meat), xtx_inv


def fit_linear_contrast(
    data: pd.DataFrame,
    formula: str,
    contrast: Mapping[str, float],
    cluster_col: str = "iso3",
) -> LinearResult:
    y, X, names = design_matrices(formula, data)
    c = np.zeros(len(names))
    for name, value in contrast.items():
        c[names.index(name)] = value
    inv = np.linalg.inv(X.T @ X)
    beta = inv @ (X.T @ y)
    clusters = data.loc[:, cluster_col].to_numpy()
    se, _ = _cluster_se_contrast(y, X, clusters, c, beta)
    estimate = float(c @ beta)
    return LinearResult(
        estimate=estimate,
        clustered_se=se,
        t_stat=estimate / se,
        nobs=len(data),
        nclusters=len(np.unique(clusters)),
        formula=formula,
    )


def wild_cluster_bootstrap_t(
    data: pd.DataFrame,
    formula: str,
    contrast: Mapping[str, float],
    reps: int = 9999,
    seed: int = 42,
    cluster_col: str = "iso3",
):
    """Restricted wild-cluster bootstrap-t with Webb six-point weights.

    The null is c'beta = 0 for the supplied linear contrast. The design matrix is
    held fixed, and the cluster-level residual multiplier is drawn independently
    from Webb's six-point distribution. Confidence intervals use bootstrap-t
    quantiles and the manuscript's small-sample corrected cluster SE convention.
    """
    y, X, names = design_matrices(formula, data)
    n, k = X.shape
    clusters = data.loc[:, cluster_col].to_numpy()
    unique = np.unique(clusters)
    c = np.zeros(len(names))
    for name, value in contrast.items():
        c[names.index(name)] = value

    inv = np.linalg.inv(X.T @ X)
    beta = inv @ (X.T @ y)
    estimate = float(c @ beta)
    se, _ = _cluster_se_contrast(y, X, clusters, c, beta)
    t_obs = estimate / se

    # Restricted least squares under c'beta = 0.
    denom = float(c @ inv @ c)
    beta_r = beta - (inv @ c) * (estimate / denom)
    fitted_r = X @ beta_r
    resid_r = y - fitted_r

    cluster_idx = [np.where(clusters == g)[0] for g in unique]
    M = inv @ X.T
    a = inv @ c
    correction = (len(unique) / (len(unique) - 1.0)) * ((n - 1.0) / (n - k))

    rng = np.random.default_rng(seed)
    t_boot = np.empty(reps)
    for b in range(reps):
        weights = rng.choice(WEBB_WEIGHTS, size=len(unique), replace=True)
        multiplier = np.empty(n)
        for j, idx in enumerate(cluster_idx):
            multiplier[idx] = weights[j]
        y_star = fitted_r + resid_r * multiplier
        beta_star = M @ y_star
        resid_star = y_star - X @ beta_star
        meat = 0.0
        for idx in cluster_idx:
            score = X[idx].T @ resid_star[idx]
            meat += float(a @ score) ** 2
        se_star = math.sqrt(correction * meat)
        t_boot[b] = float(c @ beta_star) / se_star

    p_value = float(np.mean(np.abs(t_boot) >= abs(t_obs)))
    q_low, q_high = np.quantile(t_boot, [0.025, 0.975])
    ci_low = float(estimate - q_high * se)
    ci_high = float(estimate - q_low * se)
    return {
        "estimate": estimate,
        "clustered_se": float(se),
        "wild_p": p_value,
        "wild_ci_low": ci_low,
        "wild_ci_high": ci_high,
        "t_stat": float(t_obs),
        "n": int(n),
        "clusters": int(len(unique)),
        "reps": int(reps),
        "seed": int(seed),
    }


def holm_adjust(pvalues: Iterable[float]):
    p = np.asarray(list(pvalues), dtype=float)
    m = len(p)
    order = np.argsort(p)
    adjusted_sorted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        value = (m - rank) * p[idx]
        running = max(running, value)
        adjusted_sorted[rank] = min(running, 1.0)
    out = np.empty(m)
    for rank, idx in enumerate(order):
        out[idx] = adjusted_sorted[rank]
    return out
