import polars as pl
from scipy import stats
from config import RAW_CSV_PATH, AB_TEST_RESULT_PATH

# Load cleaned dataset
df = pl.read_csv(RAW_CSV_PATH)

# Find median sleep duration
median_sleep = df.select(pl.col("Sleep Duration").median()).item()
print(f"Median Sleep Duration: {median_sleep} hours")

# Split based on median
treatment = df.filter(pl.col("Sleep Duration") >= median_sleep)
control = df.filter(pl.col("Sleep Duration") < median_sleep)

# Count group sizes
n_treatment = treatment.shape[0]
n_control = control.shape[0]
print(f"Treatment (≥ {median_sleep}h): {n_treatment} people")
print(f"Control (< {median_sleep}h): {n_control} people")

# Warn if groups are highly imbalanced
if min(n_treatment, n_control) / max(n_treatment, n_control) < 0.5:
    print("Warning: Group sizes are highly imbalanced.")

# Define outcome columns to test
outcome_cols = [
    "Stress Level",
    "Heart Rate",
    "Quality of Sleep",
    "Physical Activity Level"
]

# Collect results
results = []

for outcome in outcome_cols:
    try:
        treatment_data = treatment[outcome].to_numpy()
        control_data = control[outcome].to_numpy()

        t_stat, p_val = stats.ttest_ind(treatment_data, control_data, equal_var=False)
        significant = p_val < 0.05

        results.append({
            "Metric": outcome,
            "T-statistic": round(t_stat, 3),
            "P-value": round(p_val, 4),
            "Significant": "Yes" if significant else "No"
        })

    except Exception as e:
        print(f"Error testing {outcome}: {e}")

# Save results to CSV
pl.DataFrame(results).write_csv(AB_TEST_RESULT_PATH)
print(f"All A/B test results saved to {AB_TEST_RESULT_PATH}")
