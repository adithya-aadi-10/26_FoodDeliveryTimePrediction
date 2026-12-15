import os
from datetime import datetime
import requests
import streamlit as st

st.set_page_config(page_title="Food Delivery Intelligence",page_icon="🛵")
st.title("Food Delivery Intelligence")
st.caption("Team 26 | Model trained on synthetic data")
with st.form("order"):
    rider=st.number_input("Rider ID (0 for new rider)",min_value=0,max_value=2000,value=0,step=1)
    distance=st.number_input("Distance (km)",.3,25.,5.)
    prep=st.number_input("Estimated preparation (minutes)",3.,45.,12.)
    rating=st.slider("Rider rating",3.5,5.,4.5)
    active=st.number_input("Active orders",1,8,2)
    weather=st.selectbox("Weather",["Clear","Cloudy","Rainy"])
    traffic=st.selectbox("Traffic",["Low","Medium","High"])
    vehicle=st.selectbox("Vehicle",["Motorcycle","Scooter","Bicycle"])
    zone=st.selectbox("Zone",["Urban","Suburban","Rural"])
    date=st.date_input("Order date")
    time=st.time_input("Order time")
    submit=st.form_submit_button("Predict delivery time")
if submit:
    payload=dict(rider_id=rider if rider>0 else None,order_timestamp=datetime.combine(date,time).isoformat(),distance_km=distance,preparation_time_min=prep,rider_rating=rating,active_orders=active,weather=weather,traffic_level=traffic,vehicle_type=vehicle,city_zone=zone)
    try:
        response=requests.post(os.getenv("API_URL","http://localhost:8000")+"/predict",json=payload,timeout=15)
        response.raise_for_status()
        st.metric("Estimated delivery time",f"{response.json()['predicted_delivery_time_min']:.1f} minutes")
    except (requests.RequestException,ValueError,KeyError):
        st.error("Prediction service unavailable. Check API and model setup.")
st.info("Demonstration only; not validated on real deliveries.")
