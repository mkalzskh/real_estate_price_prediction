from pathlib import Path
import numpy as np, pandas as pd
rng=np.random.default_rng(42)
n=500
area=rng.uniform(25,110,n).round(1)
rooms=rng.integers(1,5,n)
floor=rng.integers(1,17,n)
total=np.maximum(floor,rng.integers(5,18,n))
lat=rng.uniform(51.65,51.85,n)
lon=rng.uniform(55.00,55.20,n)
segment=rng.choice(["secondary","new_building"],n)
price=(area*rng.uniform(65000,115000,n)+rooms*180000+ (segment=="new_building")*250000 + rng.normal(0,350000,n)).clip(1)
df=pd.DataFrame({"price":price.round(0),"area":area,"rooms":rooms,"floor":floor,"total_floors":total,
                 "latitude":lat,"longitude":lon,"market_segment":segment,"source":"synthetic_demo"})
p=Path("data/processed"); p.mkdir(parents=True,exist_ok=True)
df.to_csv(p/"demo_real_estate.csv",index=False)
print("Создан ИСКУССТВЕННЫЙ демонстрационный датасет:",len(df),"строк")
