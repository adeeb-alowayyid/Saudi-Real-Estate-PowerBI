"""Reads the 25 quarterly MOJ sales files (2020 Q1 - 2026 Q1) into one table with English column names.
The files use three different layouts (2023 Q1-Q3 differ), so columns are mapped by name, not position."""
import pandas as pd, glob, os
SRC = os.environ.get("RE_SRC", "/home/claude/re-data/moj/sales")
MAP = {"المنطقة":"region","المدينة":"city","المدينة / الحي":"district","الحي":"district","الرقم المرجعي للصفقة":"ref","رقم مرجعي":"ref",
       "تاريخ الصفقة ميلادي":"date","التاريخ":"date","تاريخ الصفقة هجري":"date_h","تصنيف العقار":"class","نوع العقار":"ptype",
       "عدد العقارات":"n_props","السعر":"price","السعر بالريال السعودي":"price","المساحة":"area"}
def load():
    frames=[]
    for f in sorted(glob.glob(f"{SRC}/MOJ-Sales-20*-Q*.csv*")):
        df=pd.read_csv(f, dtype=str, encoding="utf-8-sig")
        df.columns=[c.strip().lstrip("﻿") for c in df.columns]
        df=df[[c for c in df.columns if c in MAP]].rename(columns=MAP)
        for c in set(MAP.values())-set(df.columns): df[c]=None
        df["file"]=os.path.basename(f).split(".")[0]
        frames.append(df[sorted(set(MAP.values()))+["file"]])
    return pd.concat(frames, ignore_index=True)
if __name__=="__main__":
    d=load(); print(d.shape); print(d.groupby("file").size().to_string())
    d.to_parquet("/tmp/re_raw.parquet")
