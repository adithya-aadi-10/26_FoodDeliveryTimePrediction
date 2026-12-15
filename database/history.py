"""Fetch completed-order history using parameterized PostgreSQL queries."""
import os
import psycopg

def rider_history(rider_id, timestamp):
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT avg(actual_delivery_time_min), count(*) FROM (
                SELECT actual_delivery_time_min FROM orders
                WHERE rider_id=%s AND order_timestamp < %s
                AND order_timestamp + actual_delivery_time_min * interval '1 minute' <= %s
                ORDER BY order_timestamp DESC, order_id DESC LIMIT 20
            ) AS completed""",(rider_id,timestamp,timestamp))
            mean,count=cur.fetchone()
            return {"rider_previous_20_mean":mean,"rider_history_count":count}
