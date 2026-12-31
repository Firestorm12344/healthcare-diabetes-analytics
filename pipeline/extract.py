"""Read the two original UCI files without changing their contents."""
import csv
from pathlib import Path
import pandas as pd

CODE_FIELDS = ["admission_type_id", "admission_source_id", "discharge_disposition_id"]

def extract(raw_dir: Path):
    data = pd.read_csv(raw_dir / "diabetic_data.csv", dtype=str, keep_default_na=False)
    mappings = {}
    current = None
    with (raw_dir / "IDS_mapping.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.reader(file):
            if not row or not row[0].strip():
                continue
            code = row[0].strip()
            if code in CODE_FIELDS:
                current = code
                mappings[current] = {}
            elif current and code.isdigit():
                if len(row) < 2:
                    raise ValueError(f"Missing description for {current} code {code}")
                description = row[1].strip()
                if code in mappings[current] and mappings[current][code] != description:
                    raise ValueError(f"Conflicting description for {current} code {code}")
                mappings[current][code] = description
    if set(mappings) != set(CODE_FIELDS) or any(not m for m in mappings.values()):
        raise ValueError("IDS_mapping.csv does not contain all three mapping sections")
    return data, mappings
