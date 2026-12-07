import pandas as pd
from data_pipeline.preprocessing import clean_data

def test_clean_data_removes_invalid_price_and_area():
    df=pd.DataFrame({"price":[1000000,-5,2000000],"area":[40,50,0]})
    out=clean_data(df)
    assert len(out)==1
    assert out.iloc[0]["price_per_m2"]==25000
