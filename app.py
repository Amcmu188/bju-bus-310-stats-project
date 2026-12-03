# from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

st.set_option("deprecation.showPyplotGlobalUse", False)
st.title("RideShare Cancellation Analysis")
st.caption(
    "Central question: Which city or zone has the highest cancellation rate, "
    "and are rider or driver cancellations more common in those locations?"
)

city_stats = pd.read_csv(DATA / "city_stats.csv")
zone_stats = pd.read_csv(DATA / "zone_stats.csv")
top_zone = pd.read_csv(DATA / "top_zone.csv").iloc[0]
ttest = pd.read_csv(DATA / "ttest_summary.csv").iloc[0]
regression = pd.read_csv(DATA / "regression_summary.csv").iloc[0]
chi = pd.read_csv(DATA / "chi_square_summary.csv").iloc[0]
contingency = pd.read_csv(DATA / "chi_square_contingency.csv", index_col="city")

st.subheader("Executive summary")
highest_city = city_stats.iloc[0]
st.metric(
    "Highest city cancellation rate",
    f"{highest_city['cancellation_rate_pct']:.2f}%",
    f"{highest_city['city']} - {int(highest_city['cancelled_trips'])} / "
    f"{int(highest_city['trip_requests'])}",
)
st.metric(
    "Highest-zone cancellation rate",
    f"{top_zone['cancellation_rate_pct']:.2f}%",
    f"{top_zone['zone_name']} ({top_zone['city']})",
)
st.info(
    f"Rider and driver initiator patterns: the chi-square test was "
    f"{'significant' if chi['p_value'] < 0.05 else 'not significant'} "
    f"(chi-square={chi['chi2']:.3f}, df={int(chi['df'])}, p={chi['p_value']:.4f})."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "Descriptive",
    "Houston vs. New York",
    "Regression",
    "Initiator chi-square",
])

with tab1:
    st.subheader("Cancellation rate by city")
    st.dataframe(city_stats, use_container_width=True)
    fig, ax = plt.subplots()
    ax.bar(city_stats["city"], city_stats["cancellation_rate_pct"], color="#2878B5")
    ax.set_ylabel("Cancellation rate (%)")
    ax.tick_params(axis="x", rotation=30)
    st.pyplot(fig)

    st.subheader("Top 10 pickup zones")
    top10 = zone_stats.head(10)
    st.dataframe(top10, use_container_width=True)
    st.caption(
        f"Compton benchmark: {top_zone['cancelled_trips']} / "
        f"{top_zone['trip_requests']} = {top_zone['cancellation_rate_pct']:.2f}% "
        f"(Wilson 95% CI {top_zone['ci95_low_pct']:.2f}% to "
        f"{top_zone['ci95_high_pct']:.2f}%)."
    )

with tab2:
    st.subheader("Zone-level Houston vs. New York test")
    st.write(ttest["method"])
    st.dataframe(pd.read_csv(DATA / "ttest_summary.csv"), use_container_width=True)
    st.write(
        f"Houston mean: {ttest['houston_mean_pct']:.2f}% | "
        f"New York mean: {ttest['new_york_mean_pct']:.2f}%"
    )

with tab3:
    st.subheader("Request volume and cancellation counts")
    st.dataframe(pd.read_csv(DATA / "regression_summary.csv"), use_container_width=True)
    fig, ax = plt.subplots()
    ax.scatter(zone_stats["trip_requests"], zone_stats["cancelled_trips"], color="#2878B5")
    x = zone_stats["trip_requests"]
    y = regression["intercept"] + regression["request_slope"] * x
    ax.plot(x, y, color="#C0392B")
    ax.set_xlabel("Trip requests")
    ax.set_ylabel("Cancelled trips")
    st.pyplot(fig)
    st.warning(
        "The positive count relationship reflects exposure: busier zones naturally "
        "have more cancellation opportunities. It does not establish greater cancellation risk."
    )

with tab4:
    st.subheader("City by cancellation initiator")
    st.dataframe(contingency, use_container_width=True)
    st.dataframe(pd.read_csv(DATA / "chi_square_expected.csv"), use_container_width=True)
    st.dataframe(pd.read_csv(DATA / "chi_square_summary.csv"), use_container_width=True)