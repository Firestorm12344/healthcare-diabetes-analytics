import tempfile
import unittest
from pathlib import Path
import pandas as pd
from pipeline.extract import extract
from pipeline.transform import transform, SELECTED, COLUMNS
from pipeline.validate import validate

class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        base = dict.fromkeys(SELECTED, "1")
        base.update(age="[20-30)", gender="Female", race="?", diag_1="250.00",
                    diag_2="?", diag_3="V58.67", time_in_hospital="2",
                    num_lab_procedures="3", readmitted="<30")
        rows = [
            dict(base, encounter_id="001", patient_nbr="0001", admission_type_id="6"),
            dict(base, encounter_id="002", patient_nbr="0001", readmitted="NO",
                 discharge_disposition_id="11", admission_type_id="1"),
            dict(base, encounter_id="003", patient_nbr="0002", readmitted=">30",
                 admission_type_id="1"),
        ]
        pd.DataFrame(rows, columns=SELECTED).to_csv(self.root / "diabetic_data.csv", index=False)
        (self.root / "IDS_mapping.csv").write_text(
            "admission_type_id,description\n1,Emergency\n6,NULL\n\n"
            "discharge_disposition_id,description\n1,Discharged to home\n11,Expired\n\n"
            "admission_source_id,description\n1,Physician Referral\n", encoding="utf-8")
    def tearDown(self):
        self.temp.cleanup()
    def test_transform_and_metrics(self):
        raw, mappings = extract(self.root)
        df = transform(raw, mappings)
        self.assertEqual(list(df.columns), COLUMNS)
        self.assertEqual(validate(df, len(raw), expected=None), (3, 2, 6, 2, 1))
        self.assertEqual(df.loc[0, "encounter_id"], "001")
        self.assertEqual(df.loc[0, "diag_1"], "250.00")
        self.assertEqual(df.loc[0, "admission_type"], "NULL")
        self.assertTrue(pd.isna(df.loc[0, "race"]))
        self.assertEqual(df.loc[0, "lab_procedures_per_day"], 1.5)
    def test_duplicate_rejected(self):
        raw, mappings = extract(self.root)
        raw.loc[1, "encounter_id"] = raw.loc[0, "encounter_id"]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate(transform(raw, mappings), len(raw), expected=None)
    def test_unmapped_rejected(self):
        raw, mappings = extract(self.root)
        raw.loc[0, "admission_type_id"] = "999"
        with self.assertRaisesRegex(ValueError, "Missing required"):
            validate(transform(raw, mappings), len(raw), expected=None)
    def test_invalid_los_rejected(self):
        raw, mappings = extract(self.root)
        raw.loc[0, "time_in_hospital"] = "0"
        with self.assertRaisesRegex(ValueError, "LOS"):
            transform(raw, mappings)
    def test_wrong_dataset_rejected(self):
        raw, mappings = extract(self.root)
        with self.assertRaisesRegex(ValueError, "baseline"):
            validate(transform(raw, mappings), len(raw))

if __name__ == "__main__":
    unittest.main()
