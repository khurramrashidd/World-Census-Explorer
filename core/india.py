"""India Census 2011, district level (640 districts). No Streamlit imports.

Denominators were checked against the published national figures:
sex ratio 943, worker participation 39.8%, SC 16.6%, ST 8.6%, households with electric lighting 67.2%,
latrine within premises 46.9%, LPG/PNG 28.5%, tap water 43.5%, television 47.2%, internet 3.1%.
The file's 'Households' column counts census houses (330.8 mn); the true number of households
(246.7 mn) is the sum of the household-size columns, so that is used for every household rate.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "india" / "india_districts_census_2011.csv"
TOTAL_2011 = 1_210_854_977

STATE_NAMES = {
    "NCT OF DELHI": "NCT of Delhi", "ORISSA": "Odisha", "PONDICHERRY": "Puducherry",
    "JAMMU AND KASHMIR": "Jammu and Kashmir", "DADRA AND NAGAR HAVELI": "Dadra and Nagar Haveli",
    "DAMAN AND DIU": "Daman and Diu", "ANDAMAN AND NICOBAR ISLANDS": "Andaman and Nicobar Islands",
}
HH_SIZE = ["Household_size_1_person_Households", "Household_size_2_persons_Households",
           "Household_size_3_persons_Households", "Household_size_4_persons_Households",
           "Household_size_5_persons_Households", "Household_size_6_8_persons_Households",
           "Household_size_9_persons_and_above_Households"]

# metric -> (numerator column(s), denominator, multiplier, category, unit)
#   denominators: pop, female, male, hh (households), workers, edu (persons with education data), None (count)
METRICS: dict[str, tuple] = {
    "population": ("Population", None, 1, "people", "count"),
    "households": ("_households", None, 1, "people", "count"),
    "sex_ratio": ("Female", "male", 1000, "people", "per1000m"),
    "avg_household_size": ("Population", "hh", 1, "people", "persons"),
    "age_0_29": ("Age_Group_0_29", "pop", 100, "people", "pct"),
    "age_30_49": ("Age_Group_30_49", "pop", 100, "people", "pct"),
    "age_50_plus": ("Age_Group_50", "pop", 100, "people", "pct"),
    "literates": ("Literate", "pop", 100, "education", "pct"),
    "literates_female": ("Female_Literate", "female", 100, "education", "pct"),
    "literates_male": ("Male_Literate", "male", 100, "education", "pct"),
    "graduates": ("Graduate_Education", "edu", 100, "education", "pct"),
    "higher_secondary_plus": (["Higher_Education", "Graduate_Education"], "edu", 100, "education", "pct"),
    "workers": ("Workers", "pop", 100, "work", "pct"),
    "workers_female": ("Female_Workers", "female", 100, "work", "pct"),
    "workers_male": ("Male_Workers", "male", 100, "work", "pct"),
    "main_workers": ("Main_Workers", "workers", 100, "work", "pct"),
    "farm_workers": (["Cultivator_Workers", "Agricultural_Workers"], "workers", 100, "work", "pct"),
    "electricity": ("Housholds_with_Electric_Lighting", "hh", 100, "households", "pct"),
    "latrine": ("Having_latrine_facility_within_the_premises_Total_Households", "hh", 100, "households", "pct"),
    "tap_water": ("Main_source_of_drinking_water_Tapwater_Households", "hh", 100, "households", "pct"),
    "lpg": ("LPG_or_PNG_Households", "hh", 100, "households", "pct"),
    "phone": ("Households_with_Telephone_Mobile_Phone", "hh", 100, "households", "pct"),
    "television": ("Households_with_Television", "hh", 100, "households", "pct"),
    "computer": ("Households_with_Computer", "hh", 100, "households", "pct"),
    "internet": ("Households_with_Internet", "hh", 100, "households", "pct"),
    "two_wheeler": ("Households_with_Scooter_Motorcycle_Moped", "hh", 100, "households", "pct"),
    "car": ("Households_with_Car_Jeep_Van", "hh", 100, "households", "pct"),
    "owned_home": ("Ownership_Owned_Households", "hh", 100, "households", "pct"),
    "sc": ("SC", "pop", 100, "social", "pct"),
    "st": ("ST", "pop", 100, "social", "pct"),
    "hindu": ("Hindus", "pop", 100, "religion", "pct"),
    "muslim": ("Muslims", "pop", 100, "religion", "pct"),
    "christian": ("Christians", "pop", 100, "religion", "pct"),
    "sikh": ("Sikhs", "pop", 100, "religion", "pct"),
    "buddhist": ("Buddhists", "pop", 100, "religion", "pct"),
    "jain": ("Jains", "pop", 100, "religion", "pct"),
    "other_religion": ("Others_Religions", "pop", 100, "religion", "pct"),
    "religion_not_stated": ("Religion_Not_Stated", "pop", 100, "religion", "pct"),
}
CATEGORIES = ["people", "education", "work", "households", "social", "religion"]
DENOM = {"pop": "Population", "female": "Female", "male": "Male", "hh": "_households",
         "workers": "Workers", "edu": "Total_Education"}


def _sum(df: pd.DataFrame, cols) -> pd.Series:
    cols = [cols] if isinstance(cols, str) else cols
    return df[cols].sum(axis=1)


def load(path: Path = DATA) -> pd.DataFrame:
    df = pd.read_csv(path)
    extra = pd.DataFrame({
        "state": df["State name"].map(lambda s: STATE_NAMES.get(s, s.title().replace(" And ", " and "))),
        "district": df["District name"],
        "_households": df[HH_SIZE].sum(axis=1),
    })
    return pd.concat([df, extra], axis=1)


def compute(df: pd.DataFrame) -> pd.DataFrame:
    """Metric table for any frame of raw counts (districts, or states summed)."""
    out = pd.DataFrame(index=df.index)
    for m, (num, den, mult, _, _) in METRICS.items():
        n = _sum(df, num)
        out[m] = n if den is None else n / df[DENOM[den]].where(df[DENOM[den]] > 0) * mult
    return out


def districts(df: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([df[["District code", "state", "district"]], compute(df)], axis=1)


def states(df: pd.DataFrame) -> pd.DataFrame:
    num = df.select_dtypes("number").drop(columns=["District code"]).groupby(df["state"]).sum()
    out = compute(num)
    out.insert(0, "districts", df.groupby("state").size())
    return out.reset_index().rename(columns={"index": "state"})


def national(df: pd.DataFrame) -> pd.Series:
    num = df.select_dtypes("number").drop(columns=["District code"]).sum().to_frame().T
    return compute(num).iloc[0]


def fmt(value, metric: str) -> str:
    if value is None or pd.isna(value):
        return "–"
    unit = METRICS[metric][4]
    if unit == "count":
        v = float(value)
        if v >= 1e7:
            return f"{v / 1e7:,.2f} crore"
        if v >= 1e5:
            return f"{v / 1e5:,.2f} lakh"
        return f"{v:,.0f}"
    if unit == "pct":
        return f"{value:.1f}%"
    if unit == "per1000m":
        return f"{value:.0f}"
    return f"{value:.2f}"
