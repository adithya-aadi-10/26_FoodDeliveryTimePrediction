"""Generate reproducible synthetic delivery orders; not real observations."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def generate(n=500_000, seed=42, festival=False):
    rng = np.random.default_rng(seed)
    timestamp = pd.Timestamp("2026-01-01") + pd.to_timedelta(np.sort(rng.integers(0, 180*86400, n)), unit="s")
    if festival:
        timestamp += pd.Timedelta(days=180)
    peak = np.isin(timestamp.hour, [12,13,19,20,21])
    zone = rng.choice(["Urban","Suburban","Rural"], n, p=[.55,.35,.10])
    distance = np.clip(rng.gamma(2.2,2,n), .3, 25)
    weather = rng.choice(["Clear","Cloudy","Rainy"], n, p=[.65,.2,.15])
    traffic_score = rng.random(n) + .35*peak + .15*(zone=="Urban") + .25*festival
    traffic = np.where(traffic_score>.95,"High",np.where(traffic_score>.5,"Medium","Low"))
    rider = rng.integers(1,2001,n)
    ratings = rng.uniform(3.5,5,2001)
    rating = ratings[rider]
    vehicle = rng.choice(["Motorcycle","Scooter","Bicycle"],n,p=[.6,.3,.1])
    active = np.clip(1+rng.poisson(.6+.7*peak+1.2*festival,n),1,8)
    prep = np.clip(rng.normal(12+3*peak+4*festival,4,n),3,45)
    speed = np.select([vehicle=="Bicycle",vehicle=="Scooter"],[13,23],default=27)
    travel = 60*distance/speed * np.select([traffic=="High",traffic=="Medium"],[1.65,1.25],default=1)
    target = np.maximum(5,prep+travel+3*(weather=="Rainy")+2*(active-1)+2*(5-rating)+rng.normal(0,3,n))
    return pd.DataFrame({"order_id":[f"{'F' if festival else 'O'}{i:07d}" for i in range(n)],"rider_id":rider,"order_timestamp":timestamp,"distance_km":distance.round(2),"preparation_time_min":prep.round(2),"weather":weather,"traffic_level":traffic,"rider_rating":rating.round(2),"active_orders":active,"vehicle_type":vehicle,"city_zone":zone,"actual_delivery_time_min":target.round(2)})

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--rows",type=int,default=500_000)
    p.add_argument("--output",type=Path,default=Path("data/generated"))
    p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    if a.rows<20: p.error("at least 20 rows required")
    a.output.mkdir(parents=True,exist_ok=True)
    df=generate(a.rows,a.seed)
    cuts=(int(.7*len(df)),int(.85*len(df)))
    for name,part in zip(("train","validation","test"),(df.iloc[:cuts[0]],df.iloc[cuts[0]:cuts[1]],df.iloc[cuts[1]:])):
        part.to_csv(a.output/f"{name}.csv",index=False)
        print(name,len(part))
    generate(max(20,a.rows//10),a.seed+1,True).to_csv(a.output/"festival.csv",index=False)

if __name__=="__main__":
    main()
