import React, { useEffect, useState } from "react";

const orders = Array.from({length: 12}, (_, index) => ({
  order_id: "Demo " + (index + 1),
  order_timestamp: new Date(Date.UTC(2026, 5, 15, 19, index * 3)).toISOString(),
  distance_km: 2 + index % 6,
  preparation_time_min: 9 + index % 4,
  rider_rating: 4.5,
  active_orders: 1 + index % 3,
  weather: index % 2 ? "Rainy" : "Clear",
  traffic_level: index % 3 ? "Medium" : "High",
  vehicle_type: "Scooter",
  city_zone: "Urban"
}));

function progress(order, index, minute) {
  const age = minute - index * 3;
  const initial = order.predicted_delivery_time_min;
  const prep = orders[index].preparation_time_min;
  const kitchenWait = index % 3 === 0 ? 6 : 0;
  const pickup = prep + kitchenWait;
  const roadWait = index % 4 === 1 ? 8 : 0;
  const delivered = Math.max(pickup + 1, initial + kitchenWait + roadWait + index % 5 - 2);
  const revised = initial + (age >= prep ? kitchenWait : 0) + (age >= pickup ? roadWait : 0);
  const done = age >= delivered;
  let stage = "Preparing";
  if (done) stage = "Delivered";
  else if (age >= pickup) stage = roadWait ? "Traffic delay" : "En route";
  else if (age >= prep) stage = "Kitchen delay";
  else if (age < 2) stage = "Assigning rider";
  return {id: order.order_id, age, initial, stage, done,
    remaining: done ? 0 : Math.max(0, revised - age),
    error: Math.abs(delivered - initial)};
}

export default function LiveReplay({api}) {
  const [batch, setBatch] = useState([]);
  const [minute, setMinute] = useState(0);
  const [running, setRunning] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => setMinute(value => value + 1), 1000);
    return () => clearInterval(timer);
  }, [running]);

  async function start() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch(api + "/predict/batch", {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({orders})
      });
      if (!response.ok) throw Error("Prediction service unavailable. Retry when online.");
      const data = await response.json();
      setBatch(data.predictions);
      setMinute(0);
      setRunning(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const visible = batch.map((order, index) => progress(order, index, minute)).filter(row => row.age >= 0);
  const finished = visible.filter(row => row.done);
  const complete = batch.length > 0 && finished.length === batch.length;
  useEffect(() => { if (complete) setRunning(false); }, [complete]);
  const mae = finished.reduce((sum, row) => sum + row.error, 0) / finished.length;

  return <>
    <div className="page-intro">
      <h1>Order <span>Replay</span></h1>
      <p>One second represents one minute. The API predicts initial times for 12 synthetic orders. Simulated kitchen and traffic events adjust the countdown.</p>
    </div>
    <section className="panel analysis-panel">
      <div className="actions-row">
        <button className="primary-button" onClick={start} disabled={loading || running}>
          {loading ? "Scoring…" : batch.length ? "Restart" : "Start replay"}
        </button>
        {batch.length > 0 && !complete && <button className="secondary-button" disabled={loading} onClick={() => setRunning(!running)}>{running ? "Pause" : "Resume"}</button>}
        {batch.length > 0 && !complete && <button className="secondary-button" onClick={() => setMinute(value => value + 10)}>+10 min</button>}
      </div>
      {error && <p role="alert">{error}</p>}
      <p>Minute {minute} · {finished.length} delivered · Initial ETA error {finished.length ? mae.toFixed(1) + " min MAE" : "pending"}</p>
      <div className="variance-list">{visible.map(row => <div key={row.id} className="variance-row">
        <div><strong>{row.id}</strong><span>{row.stage}</span></div>
        <div className="variance-value"><strong>{row.remaining.toFixed(1)} min left</strong><small>Initial {row.initial.toFixed(1)} min</small></div>
      </div>)}</div>
      <p>Replay outcomes use scripted delays and model estimates. Use Model Insights for held-out accuracy.</p>
    </section>
  </>;
}
