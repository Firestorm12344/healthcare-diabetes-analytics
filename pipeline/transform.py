"""Reproduce the transformations in 02_data_cleaning(1).ipynb."""
import pandas as pd
from .extract import CODE_FIELDS

SELECTED = [
    "encounter_id", "patient_nbr", "age", "gender", "race",
    "admission_type_id", "admission_source_id", "discharge_disposition_id",
    "time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient",
    "diag_1", "diag_2", "diag_3", "number_diagnoses", "readmitted",
]
NUMERIC = [
    "time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient", "number_diagnoses",
]
COLUMNS = SELECTED + [
    "age_group", "readmitted_30d", "previous_visits", "previous_inpatient_flag",
    "lab_procedures_per_day", "admission_type", "admission_source", "discharge_disposition",
]
AGE_MAPPING = {
    "[0-10)": "0-19", "[10-20)": "0-19", "[20-30)": "20-39",
    "[30-40)": "20-39", "[40-50)": "40-59", "[50-60)": "40-59",
    "[60-70)": "60-79", "[70-80)": "60-79", "[80-90)": "80+",
    "[90-100)": "80+",
}

def transform(raw, mappings):
    df = raw[SELECTED].copy().replace(["?", ""], pd.NA)
    for column in NUMERIC:
        df[column] = pd.to_numeric(df[column], errors="raise").astype("Int64")
    # Check prerequisites before dividing or constructing flags.
    if df[NUMERIC].isna().any().any():
        raise ValueError("Missing required numeric values")
    if not df["time_in_hospital"].between(1, 14).all():
        raise ValueError("LOS must be within 1–14 days")
    df["age_group"] = df["age"].map(AGE_MAPPING)
    df["readmitted_30d"] = df["readmitted"].map({"<30": 1, ">30": 0, "NO": 0}).astype("Int64")
    df["previous_visits"] = df["number_outpatient"] + df["number_emergency"] + df["number_inpatient"]
    df["previous_inpatient_flag"] = (df["number_inpatient"] > 0).astype(int)
    df["lab_procedures_per_day"] = df["num_lab_procedures"] / df["time_in_hospital"]
    for column in CODE_FIELDS:
        df[column.replace("_id", "")] = df[column].astype("string").map(mappings[column])
    return df[COLUMNS]
