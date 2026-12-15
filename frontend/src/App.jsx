import React, { useCallback, useEffect, useMemo, useState } from "react";
import BatchScoring from "./BatchScoring.jsx";
import LiveReplay from "./LiveReplay.jsx";
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, BarChart3,
  CheckCircle2, ChevronRight, Clock3, CloudRain, Database, Download,
  Gauge, Github, Layers, LayoutDashboard, MapPin, Navigation,
  RefreshCw, Route, ShieldCheck, SlidersHorizontal, Sparkles,
  TrendingUp, Truck, Wifi, Zap, Sun, Bike, AlertTriangle,
  CalendarDays, Terminal, Clock, Cloud, ListFilter
} from "lucide-react";
import {
  Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer,
  Tooltip, XAxis, YAxis
} from "recharts";

const API_URL = import.meta.env.VITE_API_URL || "https://food-delivery-time-api-26.onrender.com";
const SOURCE_REPO = "https://github.com/adithya-aadi-10/26_FoodDeliveryTimePrediction";
const OPTIONS = {
  weather: ["Clear", "Cloudy", "Rainy"],
  traffic: ["Low", "Medium", "High"],
  vehicle: ["Motorcycle", "Scooter", "Bicycle"],
  zone: ["Urban", "Suburban", "Rural"]
};

function localDateInput() {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}
const DEFAULT = {
  distance_km: 5.0,
  preparation_time_min: 12,
  rider_rating: 4.5,
  active_orders: 2,
  weather: "Clear",
  traffic_level: "Medium",
  vehicle_type: "Motorcycle",
  city_zone: "Urban",
  rider_id: "",
  order_time: localDateInput()
};
const NAV = [
  { id: "studio", label: "Prediction Studio", icon: LayoutDashboard },
  { id: "scenarios", label: "Scenario Explorer", icon: BarChart3 },
  { id: "replay", label: "Order Replay", icon: Clock3 },
  { id: "batch", label: "Batch Scoring", icon: Database },
  { id: "insights", label: "Model Insights", icon: Layers },
  { id: "system", label: "System Health", icon: Activity }
];

function buildPayload(source) {
  const datetime = new Date(source.order_time);
  if (Number.isNaN(datetime.getTime())) throw Error("Select a valid order date and time.");
  return {
    order_timestamp: datetime.toISOString(),
    distance_km: Number(source.distance_km),
    preparation_time_min: Number(source.preparation_time_min),
    rider_rating: Number(source.rider_rating),
    active_orders: Number(source.active_orders),
    weather: source.weather,
    traffic_level: source.traffic_level,
    vehicle_type: source.vehicle_type,
    city_zone: source.city_zone,
    rider_id: source.rider_id === "" ? null : Number(source.rider_id)
  };
}
async function getPrediction(data) {
  const response = await fetch(API_URL + "/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  });
  if (!response.ok) {
    let message = "Prediction API returned HTTP " + response.status;
    try {
      const error = await response.json();
      if (typeof error.detail === "string") message = error.detail;
    } catch (_) { /* Preserve the HTTP error */ }
    throw new Error(message);
  }
  const output = await response.json();
  if (!Number.isFinite(output.predicted_delivery_time_min)) {
    throw new Error("Invalid prediction from the API.");
  }
  return output;
}
function formatMinutes(n) {
  return Number.isFinite(n) ? n.toFixed(1) : "—";
}
function formatArrival(dateString, prediction) {
  const date = new Date(dateString);
  date.setMinutes(date.getMinutes() + prediction);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}
function downloadCsv(rows) {
  const escape = (v) => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
  const columns = ["scenario", "predicted_minutes", "difference_minutes", "traffic", "weather", "active_orders"];
  const lines = [columns.map(escape).join(",")];
  for (const row of rows) lines.push(columns.map((key) => escape(row[key])).join(","));
  const href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" }));
  const a = document.createElement("a");
  a.href = href;
  a.download = "routeiq_scenario_predictions.csv";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(href);
}

function LiveDot({ status }) {
  return <span className={"live-dot " + (status === "online" ? "pulse" : status === "offline" ? "offline" : "checking")} />;
}
function SectionHeading({ kicker, title, subtitle, action }) {
  return (
    <div className="section-heading">
      <div>
        <div className="eyebrow">{kicker}</div>
        <h2>{title}</h2>
        {subtitle && <p>{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}
function StatCard({ label, value, suffix, description, icon: Icon, accent }) {
  return (
    <div className={"stat-card stat-" + (accent || "mint")}>
      <div className="stat-top"><span>{label}</span><span className="stat-icon"><Icon size={18} /></span></div>
      <div className="stat-value">{value}<span>{suffix}</span></div>
      <div className="stat-caption">{description}</div>
    </div>
  );
}
function Field({ label, help, children }) {
  return <label className="field"><span className="field-label">{label}</span>{children}{help && <span className="field-help">{help}</span>}</label>;
}
function Select({ value, onChange, choices }) {
  return <select className="control" value={value} onChange={e => onChange(e.target.value)}>
    {choices.map(item => <option key={item} value={item}>{item}</option>)}
  </select>;
}
function Pill({ children, color = "neutral" }) {
  return <span className={"pill pill-" + color}>{children}</span>;
}
function BrandMark() {
  return <div className="brand">
    <div className="brand-icon"><Route size={24} strokeWidth={2.5} /></div>
    <div><div className="brand-word">Route<span>IQ</span><span className="brand-period">.</span></div><div className="brand-tagline">DELIVERY INTELLIGENCE</div></div>
  </div>;
}
function RouteArtwork() {
  return <div className="route-art" aria-hidden="true">
    <div className="map-grid" />
    <svg className="route-svg" viewBox="0 0 460 280" fill="none">
      <path d="M-20 232L150 232L150 48L305 48L305 220L500 220" stroke="#263a3c" strokeWidth="2" />
      <path d="M38 33L38 140L190 140L190 280M390 -10L390 100L500 100" stroke="#263a3c" strokeWidth="2" />
      <path d="M108 205C172 215 175 105 247 125S324 85 369 48" stroke="#b9ef62" strokeWidth="4.5" strokeLinecap="round" strokeDasharray="1 0"/>
      <path d="M108 205C172 215 175 105 247 125S324 85 369 48" stroke="#b9ef62" strokeOpacity=".22" strokeWidth="15" strokeLinecap="round"/>
      <circle cx="108" cy="205" r="17" fill="#1b2a28" stroke="#b9ef62" strokeWidth="2.5"/>
      <circle cx="108" cy="205" r="6" fill="#b9ef62"/>
      <circle cx="369" cy="48" r="17" fill="#b9ef62"/>
      <circle cx="369" cy="48" r="6" fill="#122119"/>
      <circle cx="247" cy="125" r="7" fill="#101b1c" stroke="#b9ef62" strokeWidth="3"/>
      <path d="M84 244H130" stroke="#728d89" strokeWidth="1.5" strokeLinecap="round"/>
      <path d="M345 83H394" stroke="#728d89" strokeWidth="1.5" strokeLinecap="round"/>
    </svg>
    <div className="map-pin map-pin-start"><Truck size={15} /> PICKUP</div>
    <div className="map-pin map-pin-end"><MapPin size={14} /> DELIVERY</div>
    <div className="map-float"><span className="float-signal"><Zap size={16}/></span><div><strong>Model-powered</strong><small>Intelligent ETA estimation</small></div></div>
  </div>;
}
function InfoLine({ icon: Icon, label, value }) {
  return <div className="info-line"><span className="info-label"><Icon size={16}/>{label}</span><strong>{value}</strong></div>;
}

export default function App() {
  const [view, setView] = useState("studio");
  const [form, setForm] = useState(DEFAULT);
  const [prediction, setPrediction] = useState(null);
  const [predictionDetails, setPredictionDetails] = useState(null);
  const [lastInput, setLastInput] = useState(null);
  const [scenarios, setScenarios] = useState([]);
  const [predicting, setPredicting] = useState(false);
  const [comparing, setComparing] = useState(false);
  const [predictionError, setPredictionError] = useState("");
  const [scenarioError, setScenarioError] = useState("");
  const [health, setHealth] = useState("checking");
  const [latency, setLatency] = useState(null);
  const [version, setVersion] = useState(null);
  const [diagnostics, setDiagnostics] = useState(null);

  const refreshHealth = useCallback(async () => {
    const start = performance.now();
    try {
      const response = await fetch(API_URL + "/health", { cache: "no-store" });
      if (!response.ok) throw Error("Health check failed");
      const result = await response.json();
      if (result.status !== "ok") throw Error("Unexpected health response");
      setHealth("online");
      setLatency(Math.round(performance.now() - start));
    } catch (_) {
      setHealth("offline");
      setLatency(null);
    }
    try {
      const r = await fetch(API_URL + "/version");
      if (r.ok) setVersion(await r.json());
    } catch (_) { /* Optional status detail */ }
  }, []);
  useEffect(() => {
    refreshHealth();
    const interval = setInterval(refreshHealth, 60000);
    return () => clearInterval(interval);
  }, [refreshHealth]);
  useEffect(() => {
    let active = true;
    fetch(API_URL + "/insights").then(async r => {
      if (!r.ok) throw Error("Insights unavailable");
      const data = await r.json();
      if (active) setDiagnostics(data);
    }).catch(() => { if (active) setDiagnostics(null); });
    return () => { active = false; };
  }, []);

  const update = (name, value) => setForm(current => ({ ...current, [name]: value }));
  const go = (section) => {
    setView(section);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  async function runPrediction(e) {
    e.preventDefault();
    setPredictionError("");
    setScenarios([]);
    setScenarioError("");
    setPredicting(true);
    try {
      const input = buildPayload(form);
      if (input.distance_km <= 0 || input.preparation_time_min < 0 || input.active_orders < 0) {
        throw Error("Use positive and valid order inputs.");
      }
      const estimate = await getPrediction(input);
      setPrediction(estimate.predicted_delivery_time_min);
      setPredictionDetails(estimate);
      setLastInput(input);
      setHealth("online");
    } catch (error) {
      setPredictionError(error.message || "Prediction failed. Please retry.");
      setPrediction(null);
      setPredictionDetails(null);
      setLastInput(null);
    } finally {
      setPredicting(false);
    }
  }

  async function analyzeScenarios() {
    if (!lastInput || prediction == null) return;
    setComparing(true);
    setScenarioError("");
    const configs = [
      { label: "Your current route", changes: {}, kind: "baseline" },
      { label: "Light traffic", changes: { traffic_level: "Low" }, kind: "traffic" },
      { label: "Heavy traffic", changes: { traffic_level: "High" }, kind: "traffic" },
      { label: "Rainy conditions", changes: { weather: "Rainy" }, kind: "weather" },
      { label: "High rider workload", changes: { active_orders: Math.max(lastInput.active_orders, 6) }, kind: "workload" }
    ];
    try {
      const data = await Promise.all(configs.map(async (config) => {
        const payload = { ...lastInput, ...config.changes };
        const eta = config.kind === "baseline"
          ? prediction
          : (await getPrediction(payload)).predicted_delivery_time_min;
        return {
          scenario: config.label,
          predicted_minutes: Number(eta.toFixed(2)),
          difference_minutes: Number((eta - prediction).toFixed(2)),
          traffic: payload.traffic_level,
          weather: payload.weather,
          active_orders: payload.active_orders,
          kind: config.kind
        };
      }));
      setScenarios(data);
    } catch (error) {
      setScenarioError("Scenario comparison could not complete: " + error.message);
      setScenarios([]);
    } finally {
      setComparing(false);
    }
  }

  const arrival = useMemo(
    () => prediction == null || !lastInput ? "—" : formatArrival(lastInput.order_timestamp, prediction),
    [prediction, lastInput]
  );
  const baseTravel = prediction == null || !lastInput ? null : Math.max(0, prediction - lastInput.preparation_time_min);
  const chartRows = scenarios.map(s => ({
    name: s.scenario,
    eta: s.predicted_minutes,
    delta: s.difference_minutes
  }));

  return <div className="app-shell">
    <aside className="sidebar">
      <BrandMark />
      <div className="side-section-title">WORKSPACE</div>
      <nav className="nav-list" aria-label="Main navigation">
        {NAV.map(item => {
          const Icon = item.icon;
          return <button key={item.id} type="button" aria-label={item.label} title={item.label} onClick={() => go(item.id)} className={"nav-item " + (view === item.id ? "active" : "")}>
            <Icon size={19} strokeWidth={1.8} /><span>{item.label}</span>{view === item.id && <span className="nav-selected"/>}
          </button>;
        })}
      </nav>
      <div className="side-section-title side-tools">QUICK ACCESS</div>
      <a className="nav-item nav-link" href={API_URL + "/docs"} target="_blank" rel="noreferrer"><Terminal size={19}/><span>API Explorer</span><ArrowUpRight size={16} className="nav-link-arrow"/></a>
      <a className="nav-item nav-link" href={SOURCE_REPO} target="_blank" rel="noreferrer"><Github size={19}/><span>Source Code</span><ArrowUpRight size={16} className="nav-link-arrow"/></a>
      <div className="sidebar-bottom">
        <div className="sidebar-status">
          <div className="sidebar-status-header"><span className="side-service">SYSTEM STATUS</span><Activity size={16}/></div>
          <div className="sidebar-status-state"><LiveDot status={health}/>{health === "online" ? "API operational" : health === "checking" ? "Checking service" : "Connection unavailable"}</div>
          <div className="sidebar-status-detail">{health === "online" ? "Connected to the live prediction service" : "You can still inspect model documentation"}</div>
          <button className="text-button" onClick={refreshHealth} type="button"><RefreshCw size={13}/> Refresh status</button>
        </div>
        <div className="sidebar-footer"><span className="team-circle">26</span><div><strong>Team 26</strong><small>Value Health · Track B</small></div><ChevronRight size={16}/></div>
      </div>
    </aside>

    <main className="main-content">
      <header className="topbar">
        <div className="breadcrumb"><span>WORKSPACE</span><ChevronRight size={14}/><strong>{NAV.find(x => x.id === view)?.label.toUpperCase()}</strong></div>
        <div className="topbar-right"><div className="topbar-live"><LiveDot status={health}/><span>{health === "online" ? "ALL SYSTEMS ONLINE" : health === "checking" ? "CHECKING CONNECTION" : "API UNAVAILABLE"}</span></div><div className="avatar">26</div></div>
      </header>

      {view === "studio" && <>
        <section className="hero">
          <div className="hero-copy">
            <Pill color="lime"><Sparkles size={13}/> POWERED BY MACHINE LEARNING</Pill>
            <h1>Smarter deliveries.<br/><span>Better predictions.</span></h1>
            <p>Turn delivery conditions into actionable ETA estimates with our machine-learning intelligence engine.</p>
            <div className="hero-meta">
              <span><CheckCircle2 size={15}/> Live inference API</span>
              <span><ShieldCheck size={15}/> Synthetic-data demo</span>
            </div>
          </div>
          <RouteArtwork />
        </section>

        <div className="stat-grid">
          <StatCard label="OFFLINE TEST MAE" value={diagnostics?.metrics?.test_mae != null ? formatMinutes(diagnostics.metrics.test_mae) : "—"} suffix="min" description="Actual deployed demo test set" icon={Gauge} accent="mint"/>
          <StatCard label="FESTIVAL TEST MAE" value={diagnostics?.metrics?.festival_mae != null ? formatMinutes(diagnostics.metrics.festival_mae) : "—"} suffix="min" description="Actual demo festival test" icon={TrendingUp} accent="blue"/>
          <StatCard label="EVALUATION RECORDS" value={diagnostics?.metrics?.training_rows != null ? (diagnostics.metrics.training_rows + diagnostics.metrics.validation_rows + diagnostics.metrics.test_rows + diagnostics.metrics.festival_rows).toLocaleString() : "—"} suffix="" description="Demo historical + festival rows" icon={Database} accent="orange"/>
          <StatCard label="INFERENCE SERVICE" value={health === "online" ? "Live" : health === "checking" ? "···" : "Off"} suffix="" description={health === "online" ? "Production endpoint responsive" : "Live status being monitored"} icon={Wifi} accent="purple"/>
        </div>

        <SectionHeading kicker="01 / PREDICTION WORKSPACE" title="Delivery time estimator" subtitle="Set the delivery conditions and let the live model calculate your estimated arrival time."/>
        <div className="studio-grid">
          <section className="panel input-panel">
            <div className="panel-heading"><div className="panel-heading-icon"><SlidersHorizontal size={19}/></div><div><h3>Delivery parameters</h3><p>Configure a real-time prediction request</p></div><Pill>10 INPUTS</Pill></div>
            <form onSubmit={runPrediction}>
              <div className="form-group-heading"><span>01</span> ROUTE & PREPARATION</div>
              <div className="form-grid">
                <Field label="Delivery distance" help="Kilometres"><div className="input-unit"><input className="control" aria-label="Delivery distance" type="number" min=".3" max="25" step=".1" required value={form.distance_km} onChange={e => update("distance_km",e.target.value)}/><span>km</span></div></Field>
                <Field label="Preparation estimate" help="Estimated kitchen preparation"><div className="input-unit"><input className="control" aria-label="Preparation estimate" type="number" min="3" max="45" step="1" required value={form.preparation_time_min} onChange={e => update("preparation_time_min",e.target.value)}/><span>min</span></div></Field>
                <Field label="Order date and time"><input className="control" aria-label="Order date and time" type="datetime-local" required value={form.order_time} onChange={e => update("order_time",e.target.value)}/></Field>
                <Field label="Delivery zone"><Select value={form.city_zone} choices={OPTIONS.zone} onChange={v=>update("city_zone",v)}/></Field>
              </div>
              <div className="form-group-heading"><span>02</span> EXTERNAL CONDITIONS</div>
              <div className="form-grid">
                <Field label="Traffic intensity"><Select value={form.traffic_level} choices={OPTIONS.traffic} onChange={v=>update("traffic_level",v)}/></Field>
                <Field label="Weather conditions"><Select value={form.weather} choices={OPTIONS.weather} onChange={v=>update("weather",v)}/></Field>
              </div>
              <div className="condition-tags">
                <span><Activity size={14}/> {form.traffic_level} traffic</span>
                <span>{form.weather === "Rainy" ? <CloudRain size={14}/> : form.weather === "Clear" ? <Sun size={14}/> : <Cloud size={14}/>} {form.weather} weather</span>
              </div>
              <div className="form-group-heading"><span>03</span> RIDER INFORMATION</div>
              <div className="form-grid">
                <Field label="Vehicle type"><Select value={form.vehicle_type} choices={OPTIONS.vehicle} onChange={v=>update("vehicle_type",v)}/></Field>
                <Field label="Active orders"><input className="control" type="number" aria-label="Active orders" min="1" max="8" step="1" required value={form.active_orders} onChange={e=>update("active_orders",e.target.value)}/></Field>
                <Field label="Rider rating"><div className="input-unit"><input className="control" type="number" aria-label="Rider rating" min="3.5" max="5" step=".1" required value={form.rider_rating} onChange={e=>update("rider_rating",e.target.value)}/><span>/ 5</span></div></Field>
                <Field label="Rider ID (optional)" help="Leave blank for a new rider"><input className="control" type="number" aria-label="Rider ID" min="1" max="2000" placeholder="New rider" value={form.rider_id} onChange={e=>update("rider_id",e.target.value)}/></Field>
              </div>
              {predictionError && <div className="error-alert" role="alert"><AlertTriangle size={16}/>{predictionError}</div>}
              <button className="primary-button predict-button" type="submit" disabled={predicting}>
                {predicting ? <><span className="spinner"/> Calculating your ETA...</> : <><Zap size={19} fill="currentColor"/> Predict delivery time <ArrowRight size={19}/></>}
              </button>
              <p className="form-disclaimer"><ShieldCheck size={14}/> Predictions are for demonstration and do not represent guaranteed delivery times.</p>
            </form>
          </section>

          <section className="panel output-panel">
            <div className="panel-heading"><div className="panel-heading-icon icon-lime"><Gauge size={19}/></div><div><h3>Prediction output</h3><p>Live model response</p></div><Pill color={prediction == null ? "neutral" : "green"}>{prediction == null ? "AWAITING INPUT" : "COMPLETED"}</Pill></div>
            {prediction == null ? <div className="empty-result">
              <div className="empty-ring"><div className="empty-inner"><Navigation size={44} strokeWidth={1.5}/></div></div>
              <div className="mini-graph"><span/><span/><span/><span/><span/><span/><span/></div>
              <h3>Your next ETA starts here</h3>
              <p>Configure your delivery parameters and run a prediction to see your model-generated ETA.</p>
              <div className="empty-chip"><Clock size={14}/> Ready for prediction</div>
            </div> : <>
              <div className="result-highlight">
                <div className="result-kicker"><LiveDot status="online"/> LIVE MODEL ESTIMATE</div>
                <div className="result-eyebrow">Estimated delivery time</div>
                <div className="result-number">{formatMinutes(prediction)}<span>MIN</span></div>
                <div className="arrival-pill"><Clock3 size={16}/> Expected arrival · {arrival}</div>
                {predictionDetails?.interval_80 && <p>80% delivery window · {predictionDetails.interval_80.map(formatMinutes).join("–")} min</p>}
                {predictionDetails?.similar_orders_late_over_5 != null && <p>
                  {(predictionDetails.similar_orders_late_over_5 * 100).toFixed(1)}% of {predictionDetails.calibration_count} similar synthetic orders arrived over 5 min later than estimated.
                </p>}
                <div className="result-graph" aria-hidden="true"><span/><span/><span/><span/><span/><span/><span/><span/><span/><span/><span/><span/></div>
              </div>
              <div className="result-details">
                <InfoLine icon={MapPin} label="Delivery distance" value={Number(lastInput.distance_km).toFixed(1)+" km"}/>
                <InfoLine icon={Clock3} label="Kitchen preparation" value={formatMinutes(lastInput.preparation_time_min)+" min"}/>
                <InfoLine icon={Truck} label="Remaining estimate*" value={formatMinutes(baseTravel)+" min"}/>
                <InfoLine icon={Activity} label="Traffic condition" value={lastInput.traffic_level}/>
                <InfoLine icon={Bike} label="Vehicle" value={lastInput.vehicle_type}/>
              </div>
              <div className="result-note">* Remaining estimate is ETA minus provided preparation time, not a separately trained travel-time prediction.</div>
              {predictionDetails?.explanation && <div className="result-note">
                <strong>Factors affecting this estimate</strong>
                <ul>{Object.entries(predictionDetails.explanation.minutes)
                  .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
                  .slice(0, 3)
                  .map(([name, effect]) => <li key={name}>{name.replaceAll("_", " ")} · {effect > 0 ? "+" : ""}{formatMinutes(effect)} min</li>)}</ul>
              </div>}
              <button type="button" className="secondary-button full-button" onClick={()=>go("scenarios")}><BarChart3 size={18}/> Explore scenarios <ArrowRight size={17}/></button>
            </>}
          </section>
        </div>
        <div className="feature-strip"><span><ShieldCheck size={17}/> Leakage-aware training</span><span><Gauge size={17}/> Regression-based ETA</span><span><Database size={17}/> Historical rider features</span><span><TrendingUp size={17}/> Scenario analysis</span></div>
      </>}

      {view === "scenarios" && <>
        <div className="page-intro"><Pill color="lime"><BarChart3 size={14}/> INTERACTIVE ANALYSIS</Pill><h1>Scenario <span>Explorer.</span></h1><p>Compare how your delivery estimate changes when traffic, weather or rider workload varies. Every bar is generated by the live prediction API.</p></div>
        <div className="scenarios-header">
          <div><h3>What-if comparison</h3><p>Actual model inference, not fabricated sample outputs.</p></div>
          <div className="actions-row">
            {scenarios.length > 0 && <button type="button" className="secondary-button" onClick={()=>downloadCsv(scenarios)}><Download size={17}/> Export CSV</button>}
            <button type="button" className="primary-button" onClick={analyzeScenarios} disabled={prediction==null || comparing}>{comparing ? <><span className="spinner"/> Analyzing...</> : <><Zap size={18}/> Run scenario analysis</>}</button>
          </div>
        </div>
        {prediction == null ? <div className="panel empty-scenario"><BarChart3 size={47}/><h3>Generate a prediction first</h3><p>Use the Prediction Studio to calculate a baseline ETA, then return here to explore alternative delivery conditions.</p><button type="button" className="primary-button" onClick={()=>go("studio")}>Go to Prediction Studio <ArrowRight size={17}/></button></div> :
          <>
            {scenarioError && <div className="error-alert" role="alert"><AlertTriangle size={17}/>{scenarioError}</div>}
            <div className="scenario-statline">
              <StatCard label="BASELINE ESTIMATE" value={formatMinutes(prediction)} suffix="min" description="From your most recent prediction" icon={Gauge} accent="mint"/>
              <StatCard label="SCENARIOS EVALUATED" value={String(scenarios.length)} suffix="/ 5" description="Live what-if simulations" icon={BarChart3} accent="blue"/>
              <StatCard label="LARGEST ETA DIFFERENCE" value={scenarios.length ? Math.max(...scenarios.map(s=>Math.abs(s.difference_minutes))).toFixed(1) : "—"} suffix="min" description="Versus your baseline request" icon={TrendingUp} accent="orange"/>
            </div>
            {scenarios.length > 0 ? <div className="scenario-panels">
              <div className="panel chart-panel"><SectionHeading kicker="MODEL COMPARISON" title="Predicted ETAs" subtitle="Same route, alternate operating conditions."/>
                <div className="chart-wrap"><ResponsiveContainer width="100%" height={360}>
                  <BarChart data={chartRows} layout="vertical" margin={{left:12,right:35,top:12,bottom:12}}>
                    <CartesianGrid stroke="#28323a" strokeDasharray="4 5" horizontal={false}/>
                    <XAxis type="number" tick={{fill:"#8e9c9f",fontSize:12}} axisLine={false} tickLine={false} domain={[0,"dataMax + 8"]} unit="m"/>
                    <YAxis type="category" dataKey="name" width={125} tick={{fill:"#cbd6d3",fontSize:12}} axisLine={false} tickLine={false}/>
                    <Tooltip contentStyle={{background:"#1d282e",border:"1px solid #33413e",borderRadius:12,color:"#fff"}} formatter={(v)=>[formatMinutes(v)+" min","Predicted ETA"]}/>
                    <Bar dataKey="eta" radius={[0,8,8,0]} barSize={27}>{chartRows.map((r,i)=><Cell key={r.name} fill={i===0?"#c3ef75":i===2?"#fbad77":"#65bfd3"}/>)}</Bar>
                  </BarChart>
                </ResponsiveContainer></div>
              </div>
              <div className="panel analysis-panel"><SectionHeading kicker="ETA VARIANCE" title="Condition effects" subtitle="Changes relative to the baseline model response."/>
                <div className="variance-list">{scenarios.map(s=><div className="variance-row" key={s.scenario}><div><strong>{s.scenario}</strong><span>{s.traffic} traffic · {s.weather} weather</span></div><div className="variance-value"><strong>{formatMinutes(s.predicted_minutes)} min</strong><small className={s.difference_minutes>0?"delta-higher":s.difference_minutes<0?"delta-lower":""}>{s.difference_minutes>0?"+":""}{formatMinutes(s.difference_minutes)} min</small></div></div>)}</div>
                <div className="analysis-disclaimer"><ShieldCheck size={18}/><span>These are model-based sensitivity comparisons, not causal effects. Other inputs remain unchanged.</span></div>
              </div>
            </div> : <div className="panel empty-scenario"><BarChart3 size={47}/><h3>Ready to compare conditions</h3><p>Click “Run scenario analysis” to query the live API for traffic, weather and workload alternatives.</p></div>}
          </>
        }
      </>}

      {view === "replay" && <LiveReplay api={API_URL}/>}
      {view === "batch" && <BatchScoring />}

      {view === "insights" && <>
        <div className="page-intro"><Pill color="lime"><Layers size={14}/> RESEARCH & VALIDATION</Pill><h1>Model <span>Insights.</span></h1><p>Explore the methodology, evaluation and limitations of the underlying ETA forecasting pipeline.</p></div>
        {diagnostics?.metrics?.slices && <section className="panel analysis-panel">
          <h3>Synthetic stress tests</h3>
          <p>Additional waiting time is simulated for kitchen backlog and rider shortage.</p>
          {Object.entries(diagnostics.metrics.slices).map(([name, metrics]) => <p key={name}>
            {name.replaceAll("_", " ")} · {formatMinutes(metrics.mae)} min MAE
            {metrics.coverage != null && ` · ${(100 * metrics.coverage).toFixed(1)}% window coverage`}
          </p>)}
        </section>}
        <div className="stat-grid insight-stats">
          <StatCard label="MODEL FAMILY" value={diagnostics?.metrics?.selected_model?.replaceAll("_"," ") || "—"} suffix="" description="Actual demo model selected by validation" icon={Zap} accent="mint"/>
          <StatCard label="HELD-OUT TEST MAE" value={diagnostics?.metrics?.test_mae != null ? formatMinutes(diagnostics.metrics.test_mae) : "—"} suffix="min" description="Current live model synthetic evaluation" icon={Gauge} accent="blue"/>
          <StatCard label="FESTIVAL TEST MAE" value={diagnostics?.metrics?.festival_mae != null ? formatMinutes(diagnostics.metrics.festival_mae) : "—"} suffix="min" description="Current live model festival evaluation" icon={CloudRain} accent="orange"/>
          <StatCard label="RECORDS EVALUATED" value={diagnostics?.metrics?.training_rows != null ? (diagnostics.metrics.training_rows + diagnostics.metrics.validation_rows + diagnostics.metrics.test_rows + diagnostics.metrics.festival_rows).toLocaleString() : "—"} suffix="" description="Live demo synthetic observations" icon={Database} accent="purple"/>
        </div>
        <div className="insights-grid">
          <div className="panel insight-panel"><SectionHeading kicker="VALIDATION" title="Evaluation accuracy" subtitle="MAE is lower when predictions are closer to actual synthetic delivery durations."/>
            <div className="metric-bars">
              <div className="metric-bar-row"><div className="metric-bar-top"><span>Normal test set</span><strong>{diagnostics?.metrics?.test_mae != null ? formatMinutes(diagnostics.metrics.test_mae) + " min MAE" : "Loading live metrics…"}</strong></div><div className="metric-track"><div style={{width:"82%",background:"#bcec74"}}/></div></div>
              <div className="metric-bar-row"><div className="metric-bar-top"><span>Festival shift set</span><strong>{diagnostics?.metrics?.festival_mae != null ? formatMinutes(diagnostics.metrics.festival_mae) + " min MAE" : "Loading live metrics…"}</strong></div><div className="metric-track"><div style={{width:"84%",background:"#6bbfd5"}}/></div></div>
            </div>
            <div className="insight-callout"><AlertTriangle size={18}/><span>These MAE values are measured on the currently deployed synthetic-demo model, not on real orders. The separate full-scale 500K-record benchmark is available in the GitHub evaluation report.</span></div>
          </div>
          <div className="panel insight-panel"><SectionHeading kicker="DATA PIPELINE" title="How the model works" subtitle="A reproducible workflow designed to avoid future-data leakage."/>
            <div className="pipeline-steps">
              {[["01","Generate","Synthetic delivery events"],["02","Engineer","Time, distance & rider history"],["03","Train","Chronological split & model comparison"],["04","Evaluate","Held-out and festival MAE"],["05","Serve","FastAPI real-time prediction"]].map(([n,t,d])=><div className="pipeline-step" key={n}><span>{n}</span><div><strong>{t}</strong><small>{d}</small></div><CheckCircle2 size={17}/></div>)}
            </div>
          </div>
        </div>
        {diagnostics?.feature_importance?.length > 0 && <div className="panel drivers-panel" style={{marginBottom:20}}>
          <SectionHeading kicker="LIVE PERMUTATION IMPORTANCE" title="Measured delivery-time drivers" subtitle={diagnostics.feature_importance_method + ". Importance is associative, not causal."}/>
          <div style={{width:"100%",height:350}}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={diagnostics.feature_importance.slice(0,9).map(r=>({name:r.feature,mae:Math.max(0,r.mae_increase_min)}))} layout="vertical" margin={{top:5,right:25,bottom:5,left:15}}>
                <CartesianGrid stroke="#2b3b40" horizontal={false} strokeDasharray="3 5"/>
                <XAxis type="number" tick={{fill:"#93a9a3",fontSize:11}} unit="m"/>
                <YAxis type="category" dataKey="name" width={175} tick={{fill:"#cfdfd8",fontSize:11}}/>
                <Tooltip formatter={v=>[Number(v).toFixed(3)+" minutes MAE increase","Permutation importance"]} contentStyle={{background:"#1b272d",border:"1px solid #41554c",borderRadius:10}}/>
                <Bar dataKey="mae" fill="#bdea7d" radius={[0,6,6,0]}/>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="analysis-disclaimer"><ShieldCheck size={18}/><span>These rankings come from the deployed model's validation sample. Shuffling one feature and measuring the MAE increase does not prove that changing that feature will cause a given delay reduction.</span></div>
        </div>}
        {diagnostics?.operations_report && <div className="panel drivers-panel" style={{marginBottom:20}}>
          <SectionHeading kicker="OPERATIONAL RECOMMENDATIONS" title="Insights for dispatch operations" subtitle="Generated using measured error segments and festival-shift behaviour."/>
          <div className="ops-report">{diagnostics.operations_report.split("\n").filter(s=>s.trim()).map((line,i)=><p key={i}>{line.replace(/^#+\s*/,"")}</p>)}</div>
        </div>}
        <div className="panel drivers-panel"><SectionHeading kicker="FEATURE ENGINEERING" title="What the model considers" subtitle="Available features used to estimate a delivery time, not ranked causal drivers."/>
          <div className="feature-grid">
            {[[Route,"Distance","Delivery kilometres"],[Clock3,"Prep time","Estimated kitchen duration"],[Activity,"Traffic","Low / medium / high"],[CloudRain,"Weather","Clear / cloudy / rainy"],[Truck,"Vehicle","Motorcycle / scooter / bicycle"],[Database,"Rider history","Frozen past-order aggregation"],[CalendarDays,"Order timing","Hour, weekday & peak indicator"],[Gauge,"Workload","Concurrent assigned orders"]].map(([Icon,title,detail])=><div className="feature-card" key={title}><div><Icon size={20}/></div><strong>{title}</strong><span>{detail}</span></div>)}
          </div>
        </div>
      </>}

      {view === "system" && <>
        <div className="page-intro"><Pill color="lime"><Activity size={14}/> LIVE OPERATIONS</Pill><h1>System <span>Health.</span></h1><p>Monitor the inference API and review the deployed architecture and source.</p></div>
        <div className="stat-grid">
          <StatCard label="API CONNECTIVITY" value={health === "online" ? "Live" : "Off"} suffix="" description="Current health-check response" icon={Wifi} accent={health === "online"?"mint":"orange"}/>
          <StatCard label="LAST HEALTH LATENCY" value={latency == null?"—":String(latency)} suffix={latency==null?"":"ms"} description="Measured browser round-trip" icon={Gauge} accent="blue"/>
          <StatCard label="FRONTEND" value="React" suffix="" description="Vite · Nginx static deployment" icon={Layers} accent="orange"/>
          <StatCard label="BACKEND" value="FastAPI" suffix="" description="Python · XGBoost inference" icon={Terminal} accent="purple"/>
        </div>
        <div className="insights-grid">
          <div className="panel insight-panel"><SectionHeading kicker="SERVICE ENDPOINTS" title="Live connection" subtitle="API status is checked on load and every minute."/>
            <div className="endpoint-row"><span><LiveDot status={health}/> API Health</span><strong>{health === "online"?"Operational":health === "offline"?"Unavailable":"Checking"}</strong></div>
            <div className="endpoint-row"><span>API version</span><strong>{version?.api_version || "Unknown"}</strong></div>
            <div className="endpoint-row"><span>Model tag</span><strong>{version?.model_version || "Unversioned"}</strong></div>
            <div className="endpoint-row"><span>Rider history</span><strong>Frozen training aggregates</strong></div>
            <button className="secondary-button full-button" onClick={refreshHealth} type="button"><RefreshCw size={17}/> Refresh API status</button>
          </div>
          <div className="panel insight-panel"><SectionHeading kicker="ARCHITECTURE" title="Deployment stack" subtitle="Separate services that communicate over HTTPS."/>
            <div className="architecture-flow"><div><Layers size={22}/><strong>React Dashboard</strong><span>Render · Frontend</span></div><ArrowRight size={22}/><div><Terminal size={22}/><strong>FastAPI API</strong><span>Render · Backend</span></div><ArrowRight size={22}/><div><Zap size={22}/><strong>XGBoost Model</strong><span>Synthetic demo</span></div></div>
            <div className="system-links"><a href={API_URL+"/docs"} target="_blank" rel="noreferrer">Open Swagger API <ArrowUpRight size={16}/></a><a href={SOURCE_REPO} target="_blank" rel="noreferrer">View GitHub repository <ArrowUpRight size={16}/></a></div>
          </div>
        </div>
        <div className="notice-panel"><ShieldCheck size={20}/><div><strong>Demonstration system</strong><p>No real-world delivery records, geographic routing, or production dispatch integration are connected. The application estimates durations from synthetic feature inputs.</p></div></div>
      </>}

      <footer className="footer"><div><span className="footer-logo">Route<span>IQ</span>.</span><span>Delivery Intelligence · Team 26</span></div><span>Research demo • Synthetic data only • © 2026</span></footer>
    </main>
  </div>;
}
