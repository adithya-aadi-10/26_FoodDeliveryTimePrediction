import pandas as pd
from ml.train import features, TARGET

def test_feature_contract():
    df=pd.DataFrame([dict(order_timestamp="2026-01-01 19:00:00",distance_km=5,preparation_time_min=10,rider_rating=4.5,active_orders=2,weather="Clear",traffic_level="High",vehicle_type="Scooter",city_zone="Urban",actual_delivery_time_min=42)])
    x=features(df)
    assert TARGET not in x.columns
    assert x.iloc[0]["peak"]==1
    assert x.iloc[0]["distance_band"]=="medium"
