"""Transactional full refresh of the six project-owned tables."""
from pathlib import Path
import psycopg
from .transform import COLUMNS

SQL = Path(__file__).resolve().parents[1] / "sql"

def load(csv_path, expected):
    # libpq reads PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE from the environment.
    # A single transaction means that a failed refresh restores the previous table contents.
    with psycopg.connect(connect_timeout=15) as connection:
        with connection.cursor() as cursor:
            # Serialize concurrent refreshes before changing the schema.
            cursor.execute("SELECT pg_advisory_xact_lock(101766)")
            cursor.execute((SQL / "01_schema.sql").read_text())
            cursor.execute("LOCK TABLE staging.encounters_clean, analytics.encounters, analytics.patients, analytics.admission_types, analytics.admission_sources, analytics.discharge_types IN ACCESS EXCLUSIVE MODE")
            for table in ["staging.encounters_clean", "analytics.encounters"]:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                if count not in (0, expected[0]):
                    raise ValueError(f"Refusing to overwrite unexpected existing row count in {table}: {count}")
            cursor.execute("""TRUNCATE staging.encounters_clean, analytics.encounters,
                analytics.patients, analytics.admission_types, analytics.admission_sources,
                analytics.discharge_types""")
            columns = ", ".join(COLUMNS)
            with cursor.copy(f"COPY staging.encounters_clean ({columns}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)") as copy:
                with Path(csv_path).open("rb") as file:
                    while block := file.read(1024 * 1024):
                        copy.write(block)
            cursor.execute((SQL / "03_populate.sql").read_text())
            cursor.execute((SQL / "02_views.sql").read_text())
            cursor.execute("""
                SELECT COUNT(*), COUNT(DISTINCT patient_nbr), SUM(time_in_hospital),
                       COUNT(*) FILTER (WHERE discharge_disposition_id NOT IN ('11','13','14','19','20')),
                       SUM(readmitted_30d) FILTER (WHERE discharge_disposition_id NOT IN ('11','13','14','19','20'))
                FROM analytics.v_encounters
            """)
            actual = cursor.fetchone()
            if actual != expected:
                raise ValueError(f"Database validation failed: {actual} != {expected}")
            cursor.execute("SELECT COUNT(*) FROM staging.encounters_clean")
            if cursor.fetchone()[0] != expected[0]:
                raise ValueError("Staging row count differs from the source")
            cursor.execute("SELECT COUNT(*) FROM analytics.patients")
            if cursor.fetchone()[0] != expected[1]:
                raise ValueError("Patients dimension row count differs from the source")
        # Connection context commits here only if every step succeeded.
    return actual
