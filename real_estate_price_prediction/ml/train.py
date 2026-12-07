from pathlib import Path
import pandas as pd, joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

DATA=Path("data/processed/orenburg_real_estate.csv")
if not DATA.exists(): DATA=Path("data/processed/demo_real_estate.csv")
df=pd.read_csv(DATA)
features=[c for c in ["area","rooms","floor","total_floors","kitchen_area","year_built","latitude","longitude","market_segment"] if c in df]
if "price" not in df or len(df)<30: raise SystemExit("Для обучения нужны price и не менее 30 корректных строк.")
X=df[features]; y=pd.to_numeric(df.price,errors="coerce")
valid=y.notna()&(y>0); X=X.loc[valid]; y=y.loc[valid]
numeric=[c for c in features if c!="market_segment"]; categorical=[c for c in features if c=="market_segment"]
transformers=[]
if numeric: transformers.append(("num",Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())]),numeric))
if categorical: transformers.append(("cat",Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]),categorical))
prep=ColumnTransformer(transformers)
models={"Ridge":Ridge(), "RandomForest":RandomForestRegressor(n_estimators=250,random_state=42,min_samples_leaf=2),
        "GradientBoosting":HistGradientBoostingRegressor(random_state=42)}
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42)
results=[]; best=None; best_mae=float("inf")
for name,model in models.items():
    pipe=Pipeline([("prep",prep),("model",model)])
    pipe.fit(Xtr,ytr); pred=pipe.predict(Xte)
    mae=mean_absolute_error(yte,pred); rmse=mean_squared_error(yte,pred)**0.5; r2=r2_score(yte,pred)
    results.append({"model":name,"MAE":mae,"RMSE":rmse,"R2":r2})
    if mae<best_mae: best_mae=mae; best=pipe
Path("artifacts").mkdir(exist_ok=True)
joblib.dump({"model":best,"features":features}, "artifacts/price_model.joblib")
pd.DataFrame(results).to_csv("artifacts/metrics.csv",index=False)
print(pd.DataFrame(results).to_string(index=False))
print("Сохранена модель. Источник данных:",DATA)
