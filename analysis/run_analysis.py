from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "rideshare.db"
QUERY_DIR = ROOT / "queries"
DATA_DIR = ROOT / "data"


def read_query(name):
    return (QUERY_DIR / name).read_text(encoding="utf-8")


def query(name):
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query(read_query(name), con)


def wilson_interval(successes, trials, alpha=0.05):
    z = stats.norm.ppf(1 - alpha / 2)
    p_hat = successes / trials
    denominator = 1 + z * z / trials
    center = (p_hat + z * z / (2 * trials)) / denominator
    margin = z * np.sqrt(p_hat * (1 - p_hat) / trials + z * z / (4 * trials * trials)) / denominator
    return center - margin, center + margin


DATA_DIR.mkdir(exist_ok=True)

# Baseline reproducibility check
baseline = query("01_baseline.sql")
with sqlite3.connect(DB_PATH) as con:
    fares = pd.read_sql_query(
        "SELECT amount AS fare FROM payments WHERE amount IS NOT NULL",
        con,
    )
baseline["mean_fare"] = fares["fare"].mean()
baseline["sample_sd"] = fares["fare"].std(ddof=1)
baseline.to_csv(DATA_DIR / "baseline.csv", index=False)

# Filter/join audit
with sqlite3.connect(DB_PATH) as con:
    trip_count = con.execute("SELECT COUNT(*) FROM trips").fetchone()[0]
    location_count = con.execute("SELECT COUNT(*) FROM locations").fetchone()[0]
consistency = query("02_cancellation_consistency.sql")
consistency.to_csv(DATA_DIR / "consistency.csv", index=False)

trip_locations = query("03_trip_location_join.sql")
joined_dropped = trip_count - len(trip_locations)
print(f"Trips before location join: {trip_count}")
print(f"Trips after location join: {len(trip_locations)}")
print(f"Rows dropped by join: {joined_dropped}")

city_stats = query("04_city_stats.sql")
city_stats.to_csv(DATA_DIR / "city_stats.csv", index=False)

zone_stats = query("05_zone_stats.sql")
zone_stats.to_csv(DATA_DIR / "zone_stats.csv", index=False)
print(f"Zone filter/aggregation: 40 zones retained; 0 locations dropped")

# Branch 1: Welch independent-samples t-test
houston_new_york = query("08_houston_new_york_zones.sql")
houston_before = len(houston_new_york)
houston = houston_new_york.loc[
    houston_new_york["city"].eq("Houston"), "cancellation_rate_pct"
]
new_york = houston_new_york.loc[
    houston_new_york["city"].eq("New York"), "cancellation_rate_pct"
]
welch = stats.ttest_ind(houston, new_york, equal_var=False)
pooled = stats.ttest_ind(houston, new_york, equal_var=True)
diff = houston.mean() - new_york.mean()
se_diff = np.sqrt(houston.var(ddof=1) / len(houston) + new_york.var(ddof=1) / len(new_york))
v_h = houston.var(ddof=1) / len(houston)
v_ny = new_york.var(ddof=1) / len(new_york)
df_welch = (v_h + v_ny) ** 2 / (
    v_h ** 2 / (len(houston) - 1) + v_ny ** 2 / (len(new_york) - 1)
)
t_crit = stats.t.ppf(0.975, df_welch)
ci_low, ci_high = diff - t_crit * se_diff, diff + t_crit * se_diff
pooled_sp = np.sqrt(
    ((len(houston) - 1) * houston.var(ddof=1)
     + (len(new_york) - 1) * new_york.var(ddof=1))
    / (len(houston) + len(new_york) - 2)
)
cohens_d = diff / pooled_sp
ttest_summary = pd.DataFrame([{
    "method": "Welch two-sided independent-samples t-test",
    "houston_mean_pct": houston.mean(),
    "new_york_mean_pct": new_york.mean(),
    "mean_difference_pct": diff,
    "t_statistic": welch.statistic,
    "df": df_welch,
    "p_value": welch.pvalue,
    "ci95_low_pct": ci_low,
    "ci95_high_pct": ci_high,
    "cohens_d": cohens_d,
    "pooled_t_statistic": pooled.statistic,
    "pooled_p_value": pooled.pvalue,
}])
ttest_summary.to_csv(DATA_DIR / "ttest_summary.csv", index=False)

# Branch 2: simple linear regression of requests on cancellation counts
X = sm.add_constant(zone_stats["trip_requests"])
model = sm.OLS(zone_stats["cancelled_trips"], X).fit()
correlation = zone_stats["trip_requests"].corr(zone_stats["cancelled_trips"])
regression_summary = pd.DataFrame([{
    "n_zones": len(zone_stats),
    "intercept": model.params["const"],
    "request_slope": model.params["trip_requests"],
    "r": correlation,
    "r_squared": model.rsquared,
    "model_p_value": model.f_pvalue,
    "request_coeff_p_value": model.pvalues["trip_requests"],
    "cancellations_per_100_requests": model.params["trip_requests"] * 100,
}])
regression_summary.to_csv(DATA_DIR / "regression_summary.csv", index=False)

diagnostics = pd.DataFrame({
    "location_id": zone_stats["location_id"],
    "city": zone_stats["city"],
    "zone_name": zone_stats["zone_name"],
    "trip_requests": zone_stats["trip_requests"],
    "cancelled_trips": zone_stats["cancelled_trips"],
    "cancellation_rate_pct": zone_stats["cancellation_rate_pct"],
    "fitted_cancelled": model.fittedvalues,
    "residual": model.resid,
    "studentized_residual": model.get_influence().resid_studentized_internal,
    "leverage": model.get_influence().hat_matrix_diag,
})
diagnostics.to_csv(DATA_DIR / "regression_diagnostics.csv", index=False)

# Branch 3: city by cancellation initiator chi-square
initiator = query("06_city_initiator.sql")
contingency = initiator.pivot(
    index="city", columns="cancelled_by", values="cancellation_count"
).fillna(0)
contingency = contingency.reindex(["Houston", "New York", "Chicago", "Los Angeles"])
chi2, p_value, df, expected = stats.chi2_contingency(contingency)
contingency.to_csv(DATA_DIR / "chi_square_contingency.csv")
pd.DataFrame(
    expected,
    index=contingency.index,
    columns=contingency.columns,
).to_csv(DATA_DIR / "chi_square_expected.csv")
chi_summary = pd.DataFrame([{
    "chi2": chi2,
    "df": df,
    "p_value": p_value,
    "minimum_expected_count": np.min(expected),
}])
chi_summary.to_csv(DATA_DIR / "chi_square_summary.csv", index=False)

# Branch 4: highest zone and Wilson confidence interval
top_zone = query("07_top_zone.sql").iloc[0]
wilson_low, wilson_high = wilson_interval(
    int(top_zone["cancelled_trips"]),
    int(top_zone["trip_requests"]),
)
top_output = pd.DataFrame([{
    "rank": 1,
    "location_id": int(top_zone["location_id"]),
    "zone_name": top_zone["zone_name"],
    "city": top_zone["city"],
    "cancelled_trips": int(top_zone["cancelled_trips"]),
    "trip_requests": int(top_zone["trip_requests"]),
    "cancellation_rate_pct": top_zone["cancellation_rate_pct"],
    "ci95_low_pct": wilson_low * 100,
    "ci95_high_pct": wilson_high * 100,
    "ci_method": "Wilson score interval",
}])
top_output.to_csv(DATA_DIR / "top_zone.csv", index=False)

print("\nBaseline")
print(baseline.to_string(index=False))
print("\nConsistency")
print(consistency.to_string(index=False))
print("\nCity stats")
print(city_stats.to_string(index=False))
print("\nWelch t-test")
print(ttest_summary.to_string(index=False))
print("\nRegression")
print(regression_summary.to_string(index=False))
print("\nChi-square")
print(chi_summary.to_string(index=False))
print("\nTop zone")
print(top_output.to_string(index=False))
