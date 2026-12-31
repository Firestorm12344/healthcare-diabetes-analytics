CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS staging.encounters_clean (
    encounter_id TEXT PRIMARY KEY,
    patient_nbr TEXT NOT NULL,
    age TEXT,
    gender TEXT,
    race TEXT,
    admission_type_id TEXT,
    admission_source_id TEXT,
    discharge_disposition_id TEXT,
    time_in_hospital INTEGER,
    num_lab_procedures INTEGER,
    num_procedures INTEGER,
    num_medications INTEGER,
    number_outpatient INTEGER,
    number_emergency INTEGER,
    number_inpatient INTEGER,
    diag_1 TEXT,
    diag_2 TEXT,
    diag_3 TEXT,
    number_diagnoses INTEGER,
    readmitted TEXT,
    age_group TEXT,
    readmitted_30d INTEGER,
    previous_visits INTEGER,
    previous_inpatient_flag INTEGER,
    lab_procedures_per_day DOUBLE PRECISION,
    admission_type TEXT,
    admission_source TEXT,
    discharge_disposition TEXT
);

CREATE TABLE IF NOT EXISTS analytics.patients (patient_nbr TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS analytics.admission_types (admission_type_id TEXT PRIMARY KEY, description TEXT);
CREATE TABLE IF NOT EXISTS analytics.admission_sources (admission_source_id TEXT PRIMARY KEY, description TEXT);
CREATE TABLE IF NOT EXISTS analytics.discharge_types (discharge_disposition_id TEXT PRIMARY KEY, description TEXT);

CREATE TABLE IF NOT EXISTS analytics.encounters (
    encounter_id TEXT PRIMARY KEY,
    patient_nbr TEXT NOT NULL,
    age TEXT,
    gender TEXT,
    race TEXT,
    admission_type_id TEXT,
    admission_source_id TEXT,
    discharge_disposition_id TEXT,
    time_in_hospital INTEGER,
    num_lab_procedures INTEGER,
    num_procedures INTEGER,
    num_medications INTEGER,
    number_outpatient INTEGER,
    number_emergency INTEGER,
    number_inpatient INTEGER,
    diag_1 TEXT,
    diag_2 TEXT,
    diag_3 TEXT,
    number_diagnoses INTEGER,
    readmitted TEXT,
    age_group TEXT,
    readmitted_30d INTEGER,
    previous_visits INTEGER,
    previous_inpatient_flag INTEGER,
    lab_procedures_per_day DOUBLE PRECISION
);

ALTER TABLE analytics.encounters ALTER COLUMN patient_nbr SET NOT NULL;
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid = 'analytics.encounters'::regclass AND conname = 'fk_patient') THEN
        ALTER TABLE analytics.encounters ADD CONSTRAINT fk_patient
            FOREIGN KEY (patient_nbr) REFERENCES analytics.patients(patient_nbr);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid = 'analytics.encounters'::regclass AND conname = 'fk_admission_type') THEN
        ALTER TABLE analytics.encounters ADD CONSTRAINT fk_admission_type
            FOREIGN KEY (admission_type_id) REFERENCES analytics.admission_types(admission_type_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid = 'analytics.encounters'::regclass AND conname = 'fk_admission_source') THEN
        ALTER TABLE analytics.encounters ADD CONSTRAINT fk_admission_source
            FOREIGN KEY (admission_source_id) REFERENCES analytics.admission_sources(admission_source_id);
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid = 'analytics.encounters'::regclass AND conname = 'fk_discharge_type') THEN
        ALTER TABLE analytics.encounters ADD CONSTRAINT fk_discharge_type
            FOREIGN KEY (discharge_disposition_id) REFERENCES analytics.discharge_types(discharge_disposition_id);
    END IF;
END;
$$;
