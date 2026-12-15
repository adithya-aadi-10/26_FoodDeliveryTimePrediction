import React, { useMemo, useState } from "react";
import Papa from "papaparse";
import { ArrowRight, BadgeCheck, BarChart3, CloudUpload, Download, FileSpreadsheet, Loader2, ShieldCheck, AlertTriangle, Zap } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const API = import.meta.env.VITE_API_URL || "https://food-delivery-time-api-26.onrender.com";
const FIELDS = [
  "order_id", "order_timestamp", "distance_km", "preparation_time_min",
  "weather", "traffic_level", "rider_rating", "active_orders",
  "vehicle_type", "city_zone"
];
const SAMPLE = [
  [...FIELDS,"rider_id"].join(","),
  "DEMO001,2026-12-15T12:00:00,5,12,Clear,Medium,4.5,2,Motorcycle,Urban,42",
  "DEMO002,2026-12-15T12:10:00,2.4,10,Rainy,High,4.7,3,Scooter,Suburban,"
].join("\n");

function save(name, content, mime="text/csv;charset=utf-8") {
  const url=URL.createObjectURL(new Blob([content],{type:mime}));
  const a=document.createElement("a");
  a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
  URL.revokeObjectURL(url);
}

function parseCSV(file) {
  return new Promise((resolve,reject)=>Papa.parse(file,{
    header:true,skipEmptyLines:"greedy",dynamicTyping:false,
    complete:({data,errors,meta})=>{
      if(errors.length) return reject(new Error("CSV parsing error on row "+(errors[0].row+2)+": "+errors[0].message));
      const missing=FIELDS.filter(f=>!meta.fields?.includes(f));
      if(missing.length) return reject(new Error("Missing required CSV columns: "+missing.join(", ")));
      if(data.length===0) return reject(new Error("CSV contains no order rows."));
      if(data.length>2500) return reject(new Error("UI demo limit: 2,500 orders. Use python -m ml.predict for larger datasets."));
      const identifiers=new Set();
      for(let i=0;i<data.length;i++){
        const id=String(data[i].order_id||"").trim();
        if(!id||identifiers.has(id)) return reject(new Error("Order IDs must be unique and nonempty (row "+(i+2)+")."));
        identifiers.add(id);
      }
      resolve(data);
    },
    error: reject
  }));
}

function asPayload(row) {
  const result = {
    order_id: String(row.order_id).trim(),
    order_timestamp: row.order_timestamp,
    distance_km: Number(row.distance_km),
    preparation_time_min: Number(row.preparation_time_min),
    weather: row.weather,
    traffic_level: row.traffic_level,
    rider_rating: Number(row.rider_rating),
    active_orders: Number(row.active_orders),
    vehicle_type: row.vehicle_type,
    city_zone: row.city_zone,
    rider_id: row.rider_id && String(row.rider_id).trim() ? Number(row.rider_id) : null
  };
  if (!Number.isFinite(result.distance_km) || !Number.isFinite(result.preparation_time_min) ||
      !Number.isFinite(result.rider_rating) || !Number.isFinite(result.active_orders)) {
    throw new Error("One or more numeric input fields are invalid. Check missing values.");
  }
  return result;
}

export default function BatchScoring(){
  const [file,setFile]=useState(null);
  const [rows,setRows]=useState([]);
  const [results,setResults]=useState([]);
  const [progress,setProgress]=useState(0);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const stats=useMemo(()=>{
    if(!results.length)return null;
    const vals=results.map(x=>x.predicted_delivery_time_min);
    return {count:vals.length,mean:vals.reduce((a,b)=>a+b,0)/vals.length,min:Math.min(...vals),max:Math.max(...vals)};
  },[results]);

  async function selectFile(event){
    const selected=event.target.files?.[0];
    if(!selected)return;
    setFile(selected);setResults([]);setRows([]);setProgress(0);setError("");
    try {setRows(await parseCSV(selected));}
    catch(e){setError(e.message);}
  }
  async function runBatch(){
    setError("");setResults([]);setProgress(0);setBusy(true);
    try {
      const output=[];
      for(let i=0;i<rows.length;i+=250){
        const chunk=rows.slice(i,i+250).map(asPayload);
        const response=await fetch(API+"/predict/batch",{
          method:"POST",headers:{"Content-Type":"application/json"},
          body:JSON.stringify({orders:chunk})
        });
        if(!response.ok){
          const body=await response.json().catch(()=>({}));
          const detail=typeof body.detail==="string"?body.detail:JSON.stringify(body.detail||"");
          throw new Error("API returned HTTP "+response.status+": "+detail.slice(0,400));
        }
        const body=await response.json();
        if(!Array.isArray(body.predictions)||body.predictions.length!==chunk.length)throw new Error("API returned unexpected result count");
        output.push(...body.predictions);
        setProgress(output.length);
      }
      setResults(output);
    } catch (err){setError(err.message||"Batch prediction failed");setResults([]);}
    finally {setBusy(false);}
  }

  function exportResults(){
    const lines=["order_id,predicted_delivery_time_min"];
    for(const r of results)lines.push([r.order_id,r.predicted_delivery_time_min].map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(","));
    save("Team26_TrackB_Predictions.csv",lines.join("\n")+"\n");
  }
  const chart=results.slice(0,20).map((r,i)=>({order:r.order_id.length>10?r.order_id.slice(0,10)+"…":r.order_id,minutes:r.predicted_delivery_time_min}));

  return <div className="batch-page">
    <div className="page-intro"><span className="pill pill-lime"><FileSpreadsheet size={14}/> HIDDEN-TEST READY</span><h1>Batch <span>Prediction.</span></h1>
      <p>Upload unlabelled delivery orders, score them with the live model, and export one ETA per order in the submission format.</p>
    </div>
    <div className="batch-grid">
      <section className="panel batch-upload-panel">
        <div className="panel-heading"><div className="panel-heading-icon"><CloudUpload size={20}/></div><div><h3>Upload orders</h3><p>CSV input with the required delivery features</p></div></div>
        <label className="dropzone" htmlFor="batch-file">
          <CloudUpload size={38}/><strong>Choose a test dataset</strong><span>CSV files · Up to 2,500 orders in the online demo</span>
          <small>{file?file.name:"Select an unlabelled CSV to begin"}</small>
          <input id="batch-file" type="file" accept=".csv,text/csv" onChange={selectFile}/>
        </label>
        <div className="batch-valid"><span className={"live-dot "+(rows.length?"pulse":"checking")}/>{rows.length?rows.length.toLocaleString()+" orders validated":"Awaiting CSV dataset"}</div>
        {error&&<div className="error-alert" role="alert"><AlertTriangle size={17}/>{error}</div>}
        <div className="batch-buttons">
          <button className="secondary-button" onClick={()=>save("routeiq_unlabelled_example.csv",SAMPLE)} type="button"><Download size={16}/> Example CSV</button>
          <button className="primary-button" type="button" disabled={!rows.length||busy} onClick={runBatch}>{busy?<><Loader2 size={17} className="batch-spinner"/> Processing...</>:<><Zap size={17}/> Predict all orders</>}</button>
        </div>
        {busy && <div className="batch-progress"><span>Processed {progress}/{rows.length} orders</span><div><i style={{width:(100*progress/rows.length)+"%"}}/></div></div>}
        <div className="analysis-disclaimer"><ShieldCheck size={18}/><span>For an official hidden test, use the supplied template and dataset. This demo uses a synthetic-data model and must not be claimed as official test performance.</span></div>
      </section>
      <section className="panel batch-help">
        <div className="section-heading"><div><div className="eyebrow">INPUT CONTRACT</div><h2>Expected columns</h2><p>Column names must match the API schema.</p></div></div>
        <div className="batch-fields">{FIELDS.map((field,i)=><div key={field}><span>{String(i+1).padStart(2,"0")}</span><code>{field}</code><BadgeCheck size={15}/></div>)}</div>
        <div className="batch-optional">Optional: <code>rider_id</code>. Unknown/new riders use a cold-start history value.</div>
      </section>
    </div>
    {stats&&<section className="batch-results">
      <div className="section-heading"><div><div className="eyebrow">OUTPUT / LIVE MODEL</div><h2>Batch scoring results</h2><p>All values were returned by FastAPI; no estimated numbers are fabricated in the browser.</p></div>
        <button className="primary-button" type="button" onClick={exportResults}><Download size={17}/> Export prediction CSV</button>
      </div>
      <div className="scenario-statline">
        <div className="stat-card"><div className="stat-top">SCORED ORDERS</div><div className="stat-value">{stats.count.toLocaleString()}</div><div className="stat-caption">Successful predictions</div></div>
        <div className="stat-card"><div className="stat-top">AVERAGE ETA</div><div className="stat-value">{stats.mean.toFixed(1)}<span>min</span></div><div className="stat-caption">Mean of returned predictions</div></div>
        <div className="stat-card"><div className="stat-top">ETA RANGE</div><div className="stat-value">{stats.min.toFixed(1)}–{stats.max.toFixed(1)}</div><div className="stat-caption">Minimum to maximum minutes</div></div>
      </div>
      <div className="panel batch-results-panel"><div className="section-heading"><div><div className="eyebrow">SAMPLE PREDICTIONS</div><h2>First 20 orders</h2></div></div>
        <div className="batch-results-grid"><ResponsiveContainer width="100%" height={320}><BarChart data={chart} margin={{top:8,right:15,bottom:30,left:0}}>
          <CartesianGrid stroke="#2b3b40" strokeDasharray="3 5" vertical={false}/><XAxis dataKey="order" angle={-28} textAnchor="end" tick={{fill:"#9faea9",fontSize:10}}/><YAxis tick={{fill:"#8fa5a1",fontSize:11}}/>
          <Tooltip contentStyle={{background:"#202d31",color:"#fff",border:"1px solid #4d6255",borderRadius:10}} formatter={v=>[v+" min","Predicted ETA"]}/>
          <Bar dataKey="minutes" fill="#c5ed7d" radius={[5,5,0,0]}/>
        </BarChart></ResponsiveContainer>
        <div className="batch-table"><table><thead><tr><th>Order ID</th><th>ETA (min)</th></tr></thead><tbody>{results.slice(0,20).map((r,i)=><tr key={i}><td>{r.order_id}</td><td>{r.predicted_delivery_time_min.toFixed(2)}</td></tr>)}</tbody></table></div></div>
      </div>
    </section>}
  </div>;
}
