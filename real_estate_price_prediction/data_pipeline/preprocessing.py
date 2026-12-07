from pathlib import Path
import pandas as pd
import numpy as np

# Настройте соответствия под фактические заголовки ваших выгрузок.
COLUMN_MAP = {
    "price": ["price", "Цена", "Стоимость"],
    "area": ["area", "Площадь", "Общая площадь"],
    "rooms": ["rooms", "Комнаты", "Количество комнат"],
    "floor": ["floor", "Этаж"],
    "total_floors": ["total_floors", "Этажей в доме", "Всего этажей"],
    "kitchen_area": ["kitchen_area", "Площадь кухни"],
    "latitude": ["latitude", "Широта"],
    "longitude": ["longitude", "Долгота"],
    "market_segment": ["market_segment", "Тип рынка", "Сегмент"],
    "year_built": ["year_built", "Год постройки"],
}
def normalize_columns(df):
    rename = {}
    for canonical, aliases in COLUMN_MAP.items():
        for col in df.columns:
            if str(col).strip().lower() in [a.lower() for a in aliases]:
                rename[col] = canonical
                break
    return df.rename(columns=rename)

def load_folder(folder, source):
    folder = Path(folder)
    frames=[]
    if not folder.exists(): return pd.DataFrame()
    for path in list(folder.glob("*.csv")) + list(folder.glob("*.xlsx")):
        try:
            frame = pd.read_csv(path) if path.suffix.lower()==".csv" else pd.read_excel(path)
            frame=normalize_columns(frame)
            frame["source"]=source
            frames.append(frame)
        except Exception as exc:
            print(f"Пропущен файл {path}: {exc}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

def clean_data(df):
    if df.empty: return df
    for col in ["price","area","rooms","floor","total_floors","kitchen_area","latitude","longitude","year_built"]:
        if col in df: df[col]=pd.to_numeric(df[col], errors="coerce")
    for required in ["price","area"]:
        if required not in df: raise ValueError(f"Отсутствует обязательная колонка: {required}")
    df=df.dropna(subset=["price","area"]).copy()
    df=df[(df.price>0)&(df.area>0)&(df.area<=500)]
    if "latitude" in df and "longitude" in df:
        # Предварительный прямоугольный фильтр Оренбурга; уточнить полигоном городской границы.
        valid=df.latitude.between(51.60,51.90)&df.longitude.between(54.90,55.30)
        df=df[valid | df.latitude.isna() | df.longitude.isna()]
    if "rooms" in df: df=df[df.rooms.isna() | df.rooms.between(0,20)]
    if "floor" in df: df=df[df.floor.isna() | (df.floor>=1)]
    if "total_floors" in df: df=df[df.total_floors.isna() | (df.total_floors>=1)]
    if "market_segment" in df:
        mapping={"вторичный рынок":"secondary","вторичка":"secondary","secondary":"secondary",
                 "новостройка":"new_building","первичный рынок":"new_building","new":"new_building"}
        df["market_segment"]=df.market_segment.astype(str).str.strip().str.lower().map(mapping).fillna(df.market_segment)
    else:
        df["market_segment"]="unknown"
    df["price_per_m2"]=df.price/df.area
    df=df.drop_duplicates()
    return df
