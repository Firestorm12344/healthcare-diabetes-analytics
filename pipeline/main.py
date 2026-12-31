"""One entry point: extract -> transform -> validate -> load -> publish CSV."""
import logging
import os
import tempfile
from pathlib import Path
from .extract import extract
from .transform import transform
from .validate import validate
from .load import load

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    root = Path(os.environ.get("DATA_ROOT", "data"))
    output_dir = root / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)
    logging.info("EXTRACT: reading raw CSV and mappings")
    raw, mappings = extract(root / "raw")
    logging.info("TRANSFORM: selecting and deriving 28 columns")
    df = transform(raw, mappings)
    logging.info("VALIDATE: comparing to the established UCI dataset")
    expected = validate(df, len(raw))
    # Do not replace the previously processed CSV if the database refresh fails.
    with tempfile.NamedTemporaryFile(dir=output_dir, suffix=".csv", delete=False) as tmp:
        path = Path(tmp.name)
    try:
        df.to_csv(path, index=False)
        logging.info("LOAD: refreshing only project-owned tables in one transaction")
        actual = load(path, expected)
        os.replace(path, output_dir / "encounters_clean.csv")
    finally:
        path.unlink(missing_ok=True)
    logging.info("SUCCESS encounters=%s patients=%s days=%s eligible=%s early=%s", *actual)
    logging.info("Refresh the Power BI report to import the updated view.")

if __name__ == "__main__":
    main()
