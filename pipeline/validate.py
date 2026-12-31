"""Fail fast on invalid data. Never drop or silently impute rows."""
import numpy as np
from .extract import CODE_FIELDS
from .transform import COLUMNS, NUMERIC

# The same fixed historical UCI dataset and eligibility rule as the EDA / Power BI.
EXCLUDED = {"11", "13", "14", "19", "20"}
REFERENCE = (101766, 71518, 447362, 99343, 11314)

def metrics(df):
    eligible = df.loc[~df["discharge_disposition_id"].isin(EXCLUDED)]
    return (len(df), df["patient_nbr"].nunique(), int(df["time_in_hospital"].sum()),
            len(eligible), int(eligible["readmitted_30d"].sum()))

def validate(df, raw_count, expected=REFERENCE):
    if list(df.columns) != COLUMNS or len(df) != raw_count or len(df) == 0:
        raise ValueError("Unexpected columns or row count")
    required = ["encounter_id", "patient_nbr", "age_group", "readmitted_30d",
                *CODE_FIELDS, *NUMERIC,
                "admission_type", "admission_source", "discharge_disposition"]
    if df[required].isna().any().any():
        raise ValueError("Missing required ID, category mapping or numeric value")
    if not df["encounter_id"].is_unique:
        raise ValueError("Duplicate encounter IDs")
    if (df[NUMERIC] < 0).any().any() or not df["time_in_hospital"].between(1, 14).all():
        raise ValueError("Invalid numeric range")
    if not df["readmitted_30d"].isin([0, 1]).all():
        raise ValueError("Unknown readmission label")
    if not np.isfinite(df["lab_procedures_per_day"].astype(float)).all():
        raise ValueError("Invalid laboratory intensity")
    for code in CODE_FIELDS:
        descriptions = df.groupby(code)[code.replace("_id", "")].nunique(dropna=False)
        if (descriptions > 1).any():
            raise ValueError(f"Conflicting descriptions for {code}")
    actual = metrics(df)
    if expected is not None and actual != expected:
        raise ValueError(f"Dataset does not match validated UCI baseline: {actual} != {expected}")
    return actual
