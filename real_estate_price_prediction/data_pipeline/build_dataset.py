from pathlib import Path
import pandas as pd
from data_pipeline.preprocessing import load_folder, clean_data

def main():
    a=load_folder("data/raw/avito","avito")
    d=load_folder("data/raw/domclick","domclick")
    frames=[x for x in [a,d] if not x.empty]
    if not frames:
        raise SystemExit("Нет исходных файлов. Поместите CSV/XLSX в data/raw/avito или data/raw/domclick.")
    result=clean_data(pd.concat(frames, ignore_index=True))
    out=Path("data/processed/orenburg_real_estate.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out,index=False,encoding="utf-8-sig")
    print(f"Сохранено строк: {len(result)}; файл: {out}")
if __name__=="__main__": main()
