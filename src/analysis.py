"""Associations between sleep duration and health outcomes.

Nobody was assigned to a sleep duration, so these functions estimate
associations, not treatment effects.
"""

import numpy as np
import pandas as pd
import polars as pl
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests

OUTCOMES = {
    "stress_level": "Stress level",
    "heart_rate": "Heart rate",
    "quality_of_sleep": "Quality of sleep",
    "physical_activity_level": "Physical activity",
}

# Each model adds covariates to the one before it.
MODELS = {
    "Unadjusted": "",
    "Adjusted": " + age + C(gender) + C(occupation_group)",
    "Adjusted + BMI": " + age + C(gender) + C(occupation_group) + C(bmi_group)",
}

# Occupations with fewer unique profiles than this are pooled into "Other".
MIN_OCCUPATION_PROFILES = 5


def load_data(path) -> pl.DataFrame:
    """Read the raw CSV, tidy the names and label identical profiles.

    `profile_id` is shared by rows that match on every column except Person ID.
    """
    df = pl.read_csv(path)
    df = df.rename({c: c.lower().replace(" ", "_") for c in df.columns})
    attributes = [c for c in df.columns if c != "person_id"]

    df = df.with_columns(
        pl.struct(attributes).rank("dense").alias("profile_id"),
        # "Normal" and "Normal Weight" are the same category. Obese stays separate
        # although it is small, because its mean heart rate is far above the others.
        pl.col("bmi_category").replace("Normal Weight", "Normal")
        .alias("bmi_group"),
    )
    profiles = pl.col("profile_id").n_unique().over("occupation")
    return df.with_columns(
        pl.when(profiles >= MIN_OCCUPATION_PROFILES)
        .then(pl.col("occupation"))
        .otherwise(pl.lit("Other"))
        .alias("occupation_group")
    )


def unique_profiles(df: pl.DataFrame) -> pl.DataFrame:
    """Keep one row per distinct profile."""
    return df.unique(subset="profile_id", keep="first", maintain_order=True)


def hedges_g(a, b, confidence: float = 0.95) -> tuple[float, float, float]:
    """Standardised mean difference (a - b) with a normal-approximation interval."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    n_a, n_b = len(a), len(b)
    dof = n_a + n_b - 2
    pooled_sd = np.sqrt(((n_a - 1) * a.var(ddof=1) + (n_b - 1) * b.var(ddof=1)) / dof)
    correction = 1 - 3 / (4 * dof - 1)
    g = correction * (a.mean() - b.mean()) / pooled_sd
    se = np.sqrt((n_a + n_b) / (n_a * n_b) + g**2 / (2 * (n_a + n_b)))
    z = stats.norm.ppf(0.5 + confidence / 2)
    return g, g - z * se, g + z * se


def compare_groups(df: pl.DataFrame) -> pd.DataFrame:
    """Compare people at or above the median sleep duration with the rest."""
    median = df["sleep_duration"].median()
    longer = df.filter(pl.col("sleep_duration") >= median)
    shorter = df.filter(pl.col("sleep_duration") < median)

    rows = []
    for outcome, label in OUTCOMES.items():
        a, b = longer[outcome].to_numpy(), shorter[outcome].to_numpy()
        g, low, high = hedges_g(a, b)
        rows.append(
            {
                "outcome": label,
                "median_sleep": median,
                "n_longer": len(a),
                "n_shorter": len(b),
                "mean_longer": a.mean(),
                "mean_shorter": b.mean(),
                "difference": a.mean() - b.mean(),
                "hedges_g": g,
                "g_low": low,
                "g_high": high,
                "welch_t": stats.ttest_ind(a, b, equal_var=False).statistic,
                "welch_p": stats.ttest_ind(a, b, equal_var=False).pvalue,
            }
        )
    return pd.DataFrame(rows)


def fit_models(df: pl.DataFrame, cluster: bool = False) -> pd.DataFrame:
    """Regress each outcome on hours of sleep, adding covariates step by step.

    `estimate` is the difference in the outcome per extra hour of sleep and
    `estimate_sd` is the same number in standard deviations of the outcome.
    Standard errors are HC3, or clustered by profile when `cluster` is true.
    `p_holm` corrects for testing several outcomes within each model.
    """
    data = df.to_pandas()
    rows = []
    for model, covariates in MODELS.items():
        for outcome, label in OUTCOMES.items():
            ols = smf.ols(f"{outcome} ~ sleep_duration{covariates}", data)
            if cluster:
                fit = ols.fit(cov_type="cluster", cov_kwds={"groups": data["profile_id"]})
            else:
                fit = ols.fit(cov_type="HC3")
            low, high = fit.conf_int().loc["sleep_duration"]
            sd = data[outcome].std()
            estimate = fit.params["sleep_duration"]
            rows.append(
                {
                    "model": model,
                    "outcome": label,
                    "n": int(fit.nobs),
                    "estimate": estimate,
                    "low": low,
                    "high": high,
                    "estimate_sd": estimate / sd,
                    "low_sd": low / sd,
                    "high_sd": high / sd,
                    "p": fit.pvalues["sleep_duration"],
                }
            )
    table = pd.DataFrame(rows)
    table["p_holm"] = table.groupby("model")["p"].transform(
        lambda p: multipletests(p, method="holm")[1]
    )
    return table
