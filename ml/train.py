"""Train and evaluate on synthetic orders. Run from repository root."""
import argparse
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor

from ml.history import fit_history, attach_history, COLS

TARGET = "actual_delivery_time_min"
NUM = ["distance_km","preparation_time_min","rider_rating","active_orders","hour","weekday","peak"]+COLS
CAT = ["weather","traffic_level","vehicle_type","city_zone","distance_band"]

def features(df):
    x = df.copy()
    ts = pd.to_datetime(x["order_timestamp"], errors="raise")
    x["hour"] = ts.dt.hour
    x["weekday"] = ts.dt.dayofweek
    x["peak"] = x["hour"].isin([12,13,19,20,21]).astype(int)
    x["distance_band"] = pd.cut(x["distance_km"], [-float("inf"),3,7,float("inf")], labels=["short","medium","long"]).astype(object)
    for col in COLS:
        if col not in x: x[col]=0 if col.endswith("count") else float("nan")
    return x[NUM+CAT]

def pipeline(model):
    return Pipeline([("prep",ColumnTransformer([
        ("num",SimpleImputer(strategy="median"),NUM),
        ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("encode",OneHotEncoder(handle_unknown="ignore"))]),CAT)
    ])),("model",model)])

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,default=Path("data/generated"))
    p.add_argument("--output",type=Path,default=Path("models"))
    a=p.parse_args()
    train,val,test,festival=[pd.read_csv(a.data/f"{name}.csv") for name in ["train","validation","test","festival"]]
    for df in [train,val,test,festival]:
        assert df[TARGET].notna().all() and (df[TARGET]>0).all()
    assert train.order_timestamp.max() <= val.order_timestamp.min()
    assert val.order_timestamp.max() <= test.order_timestamp.min()
    history,cutoff=fit_history(train)
    train=attach_history(train,history)
    val,test,festival=[attach_history(d,history) for d in [val,test,festival]]
    candidates={"median":DummyRegressor(strategy="median"),"random_forest":RandomForestRegressor(n_estimators=60,max_depth=14,min_samples_leaf=5,n_jobs=4,random_state=42),"xgboost":XGBRegressor(n_estimators=250,max_depth=6,learning_rate=.08,tree_method="hist",n_jobs=4,random_state=42)}
    candidates.update({"random_forest_deep":RandomForestRegressor(n_estimators=80,max_depth=20,min_samples_leaf=3,n_jobs=4,random_state=42),"xgboost_tuned":XGBRegressor(n_estimators=400,max_depth=8,learning_rate=.05,subsample=.9,colsample_bytree=.9,tree_method="hist",n_jobs=4,random_state=42)})
    scores={}; best=None; best_name=None
    for name,model in candidates.items():
        fitted=pipeline(model).fit(features(train),train[TARGET])
        scores[name]=float(mean_absolute_error(val[TARGET],fitted.predict(features(val))))
        if best_name is None or scores[name]<scores[best_name]:
            best,best_name=fitted,name
    a.output.mkdir(parents=True,exist_ok=True)
    history.to_csv(a.output/"history.csv",index=False)
    joblib.dump(best,a.output/"model.joblib")
    results={"data_source":"synthetic","validation_mae":scores,"selected_model":best_name,
             "training_rows":int(len(train)),"validation_rows":int(len(val)),
             "test_rows":int(len(test)),"festival_rows":int(len(festival)),
             "history_events":int(len(history)),"history_window":20,
             "history_protocol":"SQL rolling 20 completed training orders, strict prediction-time as-of lookup; no validation/test labels used"}
    for name,df in [("test",test),("festival",festival)]:
        pred=best.predict(features(df)).clip(min=0)
        results[name+"_mae"]=float(mean_absolute_error(df[TARGET],pred))
        if name=="test":
            Path("predictions").mkdir(exist_ok=True)
            pd.DataFrame({"order_id":df.order_id,"predicted_delivery_time_min":pred}).to_csv("predictions/synthetic_test.csv",index=False)
    (a.output/"metrics.json").write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))

if __name__=="__main__":
    main()
