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
    # An actionable, approximately one-page brief grounded in computed metrics.
    top_five = table.head(5)
    target_segments = sorted(
        (s for s in segments if s["dataset"] == "test" and s["count"] >= 30),
        key=lambda s:s["mae"], reverse=True
    )[:6]
    relative_change = (
        100 * summary["festival_mae_change"] / summary["test_mae"]
        if summary["test_mae"] > 0 else 0
    )
    report = [
        "# Delivery Operations: One-Page Recommendation Brief",
        "",
        "**Evidence scope:** All observations and outcomes are synthetic. "
        "Recommendations are hypotheses for operational testing, not causal findings.",
        "",
        "## 1. Model quality and shift",
        f"- Normal held-out MAE: **{summary['test_mae']:.2f} min**.",
        f"- Festival scenario MAE: **{summary['festival_mae']:.2f} min** "
        f"({relative_change:+.1f}% relative to normal).",
        "- MAE is an average absolute error: it does not show whether a particular "
        "order will be late or guarantee an arrival window.",
        "",
        "## 2. Measured prediction drivers",
        "Validation-set permutation importance: higher positive values mean larger "
        "MAE degradation when the corresponding feature is shuffled.",
    ]
    for row in top_five.itertuples(index=False):
        report.append(f"- **{row.feature}:** +{row.mae_increase_min:.3f} min MAE "
                      f"(permutation variability {row.std:.3f}).")
    report.extend(["",
        "## 3. Where errors concentrate",
        "Highest observed MAE among test segments with at least 30 orders:"
    ])
    for row in target_segments:
        report.append(
            f"- **{row['feature']}={row['segment']}:** MAE {row['mae']:.2f} min; n={row['count']}."
        )
    report.extend([
        "",
        "## 4. Prioritised operational actions",
        "1. **Calibrate ETA buffers by segment.** Inspect traffic, weather, distance "
        "and zone-specific residuals before offering a customer-facing arrival "
        "window. Test the change on a fresh, time-separated dataset.",
        "2. **Monitor rider workload and restaurant estimates.** Compare proposed "
        "reassignment or staffing changes using controlled operational experiments. "
        "Do not equate predictive feature importance with a causal lever.",
        "3. **Prepare for festival traffic shifts.** Track MAE and signed error "
        "separately on festival and normal days, retrain after collecting "
        "representative labelled festival deliveries, and verify calibration.",
        "4. **Keep historical features strictly past-only.** Source rolling rider "
        "statistics exclusively from deliveries completed before the prediction "
        "timestamp. Monitor snapshot freshness and cold-start rider frequency.",
        "5. **Deploy with safeguards.** Validate missing/invalid inputs, log "
        "aggregate errors (not private customer data), version models, and keep "
        "a conservative fallback ETA when the inference service is unavailable.",
        "",
        "## 5. Limits and next measurement",
        "The current generator does not model real road networks, cancellations, "
        "restaurants, courier travel traces or customer-level outcomes. Before "
        "production, evaluate on real anonymised chronological orders, compare "
        "signed bias/MAE by segment, and conduct an A/B test of customer "
        "satisfaction, lateness and cancellation rates."
    ])
    (a.output/"operations.md").write_text("\n\n".join(report)+"\n")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    main()
