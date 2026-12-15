"""Evaluate feature importance on validation data and report held-out errors."""
import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.inspection import permutation_importance
from ml.train import features, TARGET
from ml.history import attach_history

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,default=Path("data/generated"))
    p.add_argument("--model",type=Path,default=Path("models/model.joblib"))
    p.add_argument("--output",type=Path,default=Path("reports"))
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    model=joblib.load(a.model)
    history=pd.read_csv(a.model.parent/"history.csv")
    val=attach_history(pd.read_csv(a.data/"validation.csv"),history)
    sample=val.sample(min(5000,len(val)),random_state=42)
    x=features(sample)
    importance=permutation_importance(model,x,sample[TARGET],scoring="neg_mean_absolute_error",n_repeats=5,random_state=42,n_jobs=1)
    table=pd.DataFrame({"feature":x.columns,"mae_increase_min":importance.importances_mean,"std":importance.importances_std}).sort_values("mae_increase_min",ascending=False)
    table.to_csv(a.output/"feature_importance.csv",index=False)
    segments=[]
    summary={}
    for name in ["test","festival"]:
        df=attach_history(pd.read_csv(a.data/f"{name}.csv"),history)
        df["absolute_error"]=(df[TARGET]-model.predict(features(df)).clip(min=0)).abs()
        summary[name+"_mae"]=float(df.absolute_error.mean())
        for col in ["traffic_level","weather","city_zone","vehicle_type","active_orders"]:
            grouped=df.groupby(col).absolute_error.agg(["mean","size"]).reset_index()
            for _,r in grouped.iterrows():
                segments.append({"dataset":name,"feature":col,"segment":str(r[col]),"mae":float(r["mean"]),"count":int(r["size"])})
    pd.DataFrame(segments).to_csv(a.output/"segment_errors.csv",index=False)
    summary["festival_mae_change"]=summary["festival_mae"]-summary["test_mae"]
    (a.output/"robustness.json").write_text(json.dumps(summary,indent=2))
    top=table.iloc[0]
    report=["# Operational analysis","Synthetic data only; results do not establish real-world causal effects.",f"Highest permutation importance: {top.feature} (MAE increase {top.mae_increase_min:.2f} minutes).",f"Normal test MAE: {summary['test_mae']:.2f} minutes.",f"Festival MAE: {summary['festival_mae']:.2f} minutes."]
    if summary["festival_mae_change"]>0:
        report.append("Recommendation: collect representative festival observations and validate recalibration before deployment.")
    else:
        report.append("No increase in aggregate MAE was observed in this simulated festival scenario; validate on real data before deployment.")
    worst=max((s for s in segments if s["count"]>=30),key=lambda s:s["mae"],default=None)
    if worst:
        report.append(f"Investigate high-error segment: {worst['dataset']} / {worst['feature']}={worst['segment']} (MAE {worst['mae']:.2f}, n={worst['count']}).")
    (a.output/"operations.md").write_text("\n\n".join(report)+"\n")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    main()
