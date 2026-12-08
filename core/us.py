"""US 1994 Census extract ('Adult', UCI). No Streamlit imports."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "us" / "adult.csv"
COLUMNS = ["age", "workclass", "fnlwgt", "education", "education_years", "marital_status", "occupation",
           "relationship", "race", "gender", "capital_gain", "capital_loss", "hours_per_week",
           "native_country", "income"]
CATEGORICAL = ["workclass", "education", "marital_status", "occupation", "relationship", "race", "gender",
               "native_country"]
EDUCATION_ORDER = ["Preschool", "1st-4th", "5th-6th", "7th-8th", "9th", "10th", "11th", "12th", "HS-grad",
                   "Some-college", "Assoc-voc", "Assoc-acdm", "Bachelors", "Masters", "Prof-school", "Doctorate"]


def load(path: Path = DATA) -> pd.DataFrame:
    df = pd.read_csv(path, header=None, names=COLUMNS, skipinitialspace=True, na_values=["?"])
    for c in CATEGORICAL + ["income"]:
        df[c] = df[c].fillna("Unknown").astype(str).str.strip().replace({"nan": "Unknown", "": "Unknown"})
    df["high_income"] = df["income"].str.startswith(">")
    return df.drop(columns=["fnlwgt"])


def share_high(df: pd.DataFrame, by: str) -> pd.DataFrame:
    g = df.groupby(by).agg(people=("high_income", "size"), high=("high_income", "mean")).reset_index()
    if by == "education":
        g[by] = pd.Categorical(g[by], EDUCATION_ORDER, ordered=True)
        return g.sort_values(by)
    return g.sort_values("high", ascending=False)
