from data.generate import generate
import pandas as pd

def test_generator():
    a=generate(100,42)
    b=generate(100,42)
    pd.testing.assert_frame_equal(a,b)
    assert a.order_id.is_unique
    assert a.order_timestamp.is_monotonic_increasing
    assert (a.actual_delivery_time_min>0).all()
    assert (a.distance_km>0).all()

def test_festival():
    a=generate(100,42)
    b=generate(100,43,True)
    assert b.order_timestamp.min()>a.order_timestamp.max()
    assert not set(a.order_id)&set(b.order_id)
