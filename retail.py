"""Point-in-time retail proxy labels. No customer IDs in exports."""
import pandas as pd
import numpy as np, zipfile
from common import source
URL="https://archive.ics.uci.edu/static/public/352/online+retail.zip"
FEATURES=["recency","frequency","spend","units","variety","avg_order","country","tenure"]
def ingest():
    with source("retail.zip",URL) as (path, provenance):
        with zipfile.ZipFile(path) as z:
            books=[name for name in z.namelist() if name.endswith(".xlsx")]
            if len(books)!=1: raise ValueError("expected one UCI workbook")
            data=pd.read_excel(z.open(books[0]), dtype={"InvoiceNo":str, "StockCode":str},engine="openpyxl")
    initial=len(data)
    # Positive non-cancelled transactions only, not net revenue.
    data=data.dropna(subset=["CustomerID","InvoiceDate","InvoiceNo","StockCode","Quantity","UnitPrice","Country"]).drop_duplicates()
    data=data[(~data.InvoiceNo.str.startswith("C")) & (data.Quantity>0) & (data.UnitPrice>0)]
    data["sales"]=data.Quantity*data.UnitPrice
    return data.sort_values("InvoiceDate"), provenance|{"raw_rows":initial,"clean_rows":len(data)}
def snapshot(data, date, horizon=30):
    t=pd.Timestamp(date)
    if t+pd.Timedelta(days=horizon)>data.InvoiceDate.max(): raise ValueError("right-censored labels")
    prior=data[data.InvoiceDate<t]
    recent=prior[prior.InvoiceDate>=t-pd.Timedelta(days=120)]
    a=recent.groupby("CustomerID").agg(last=("InvoiceDate","max"),frequency=("InvoiceNo","nunique"),spend=("sales","sum"),units=("Quantity","sum"),variety=("StockCode","nunique"),country=("Country","last"))
    a["recency"]=(t-a.pop("last")).dt.total_seconds()/86400
    a["tenure"]=(t-prior.groupby("CustomerID").InvoiceDate.min()).dt.total_seconds()/86400
    a["avg_order"]=a.spend/a.frequency
    futures=data[(data.InvoiceDate>=t)&(data.InvoiceDate<t+pd.Timedelta(days=horizon))].groupby("CustomerID").sales.sum()
    a["gross_30d"]=futures.reindex(a.index).fillna(0)
    a["inactive_30d"]=(a.gross_30d==0).astype(int)
    return a
def splits(data):
    groups=[snapshot(data,d) for d in ["2011-04-01","2011-05-01","2011-06-01","2011-07-01","2011-08-01","2011-09-01"]]
    return pd.concat(groups[:4]), groups[4], groups[5]
