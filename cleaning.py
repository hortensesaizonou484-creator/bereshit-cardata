"""Cleaning applied on demand to the pages scraped in the app (same steps as the notebooks)."""
import pandas as pd


def _digits(s):
    return s.astype("string").str.replace(r"\D", "", regex=True)


def clean_source_1(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.drop(columns=["condition_raw"], errors="ignore")
    df["price"] = _digits(df["price"].str.replace(" F CFA", "", regex=False))
    df["mileage"] = _digits(df["mileage"])
    df["owner"] = df["owner"].str.replace("Par ", "", regex=False).str.strip()
    df["vehi_categ"] = [
        (v or "").replace(c or "", "").strip() or None for v, c in zip(df["vehi_categ"], df["condition"])
    ]
    for col in ["year", "price", "mileage"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates().reset_index(drop=True)
    for col in ["price", "mileage"]:
        df[col] = df[col].fillna(df[col].median())
    for col in ["transmission", "fuel_type"]:
        if df[col].notna().any():
            df[col] = df[col].fillna(df[col].mode()[0])
    for col in ["year", "price", "mileage"]:
        df[col] = df[col].round().astype("Int64")
    return df


def clean_source_2(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["price"] = _digits(df["price"])
    df["mileage"] = _digits(df["mileage"].str.upper().str.replace("KM", "", regex=False))
    for col in ["year", "price", "mileage"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates().reset_index(drop=True)
    for col in ["year", "price", "mileage"]:
        df[col] = df[col].fillna(df[col].median()).round().astype("Int64")
    return df
