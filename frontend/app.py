import os
from datetime import datetime
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Food Delivery Intelligence", page_icon="🛵")
st.title("Food Delivery Intelligence")
st.caption("Team 26 | Model trained on synthetic data")
api = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
page = st.sidebar.radio(
    "View", ["Predict", "Operations", "Model comparison", "Festival simulator"]
)
if page != "Predict":
    try:
        response = requests.get(api + "/evaluation", timeout=15)
        response.raise_for_status()
        metrics = response.json()
    except (requests.RequestException, ValueError):
        st.error("Evaluation unavailable. Check the API connection.")
        st.stop()
    st.subheader(page)
    st.caption(
        f"Serving {metrics['selected_model']} · {metrics['splits']['test']['rows']:,} test orders"
    )
    if page == "Festival simulator":
        st.caption(
            "Compare measured errors on the same synthetic festival orders with extra unobserved delays."
        )
        kitchen = st.checkbox("Kitchen backlog on orders with 3+ active deliveries")
        shortage = st.checkbox("Rider shortage in high traffic")
        scenario = {
            (False, False): "festival",
            (True, False): "kitchen_backlog",
            (False, True): "rider_shortage",
            (True, True): "combined",
        }[kitchen, shortage]
        reference = metrics["slices"]["festival"]
        current = metrics["slices"][scenario]
        left, right = st.columns(2)
        left.metric(
            "Mean error",
            f"{current['mae']:.2f} min",
            f"{current['mae'] - reference['mae']:+.2f} min",
            delta_color="inverse",
        )
        right.metric(
            "Over 10 min late",
            f"{current['late_over_10']:.1%}",
            f"{100 * (current['late_over_10'] - reference['late_over_10']):+.1f} pp",
            delta_color="inverse",
        )
        if current["coverage"] is not None:
            st.metric("Orders inside the ETA window", f"{current['coverage']:.1%}")
        st.caption(
            "Changes are relative to the festival baseline. Assumed extra waits average 4 minutes for kitchen backlog and 6 for rider shortage among affected orders."
        )
    elif page == "Operations":
        slices = pd.DataFrame.from_dict(metrics["slices"], orient="index")
        st.bar_chart(
            slices[["mae", "p90_error_abs"]].rename(
                columns={
                    "mae": "Mean absolute error (min)",
                    "p90_error_abs": "90th percentile (min)",
                }
            )
        )
        rates = slices[["within_5", "late_over_10", "coverage"]].rename(
            columns={
                "within_5": "Within 5 min",
                "late_over_10": "Over 10 min late",
                "coverage": "Window coverage",
            }
        )
        st.dataframe((rates * 100).round(1), use_container_width=True)
        st.caption(
            "Rates in %. Kitchen and rider shocks add simulated delays to festival orders."
        )
    else:
        scores = {**metrics["validation_mae"], **metrics["validation_experiments"]}
        st.write("Validation MAE in minutes · lower is better")
        st.bar_chart(pd.Series(scores, name="MAE").sort_values())
        st.caption("Experiments are scored separately from deployment candidates.")
    st.stop()

with st.form("order"):
    rider = st.number_input(
        "Rider ID (0 for new rider)", min_value=0, max_value=2000, value=0, step=1
    )
    distance = st.number_input("Distance (km)", 0.3, 25.0, 5.0)
    prep = st.number_input("Estimated preparation (minutes)", 3.0, 45.0, 12.0)
    rating = st.slider("Rider rating", 3.5, 5.0, 4.5)
    active = st.number_input("Active orders", 1, 8, 2)
    weather = st.selectbox("Weather", ["Clear", "Cloudy", "Rainy"])
    traffic = st.selectbox("Traffic", ["Low", "Medium", "High"])
    vehicle = st.selectbox("Vehicle", ["Motorcycle", "Scooter", "Bicycle"])
    zone = st.selectbox("Zone", ["Urban", "Suburban", "Rural"])
    date = st.date_input("Order date")
    time = st.time_input("Order time")
    submit = st.form_submit_button("Predict delivery time")
if submit:
    payload = dict(
        rider_id=rider if rider > 0 else None,
        order_timestamp=datetime.combine(date, time).isoformat(),
        distance_km=distance,
        preparation_time_min=prep,
        rider_rating=rating,
        active_orders=active,
        weather=weather,
        traffic_level=traffic,
        vehicle_type=vehicle,
        city_zone=zone,
    )
    try:
        response = requests.post(api + "/predict", json=payload, timeout=15)
        response.raise_for_status()
        result = response.json()
        st.metric(
            "Estimated delivery time",
            f"{result['predicted_delivery_time_min']:.1f} minutes",
        )
        if result.get("interval_80"):
            low, high = result["interval_80"]
            st.write(f"Estimated range **{low:.1f}–{high:.1f} minutes**")
            st.caption(
                "Calibrated for 80% coverage on synthetic orders. Disruptions can reduce coverage."
            )
        if result.get("explanation"):
            explanation = result["explanation"]
            effects = pd.Series(explanation["minutes"])
            effects.index = effects.index.str.replace("_", " ").str.capitalize()
            st.subheader("What changed this estimate?")
            st.caption(
                f"SHAP contributions in minutes relative to {explanation['base']:.1f} min. Positive values increase the estimate."
            )
            st.bar_chart(effects.loc[effects.abs().nlargest(5).index], horizontal=True)
        st.caption(
            "Rider history included"
            if result.get("history_used")
            else "No past rider data used"
        )
    except (requests.RequestException, ValueError, KeyError):
        st.error("Prediction service unavailable. Check API and model setup.")
st.info("Demonstration only; not validated on real deliveries.")
