INSERT INTO analytics.patients (patient_nbr) SELECT DISTINCT patient_nbr FROM staging.encounters_clean;
INSERT INTO analytics.admission_types (admission_type_id, description) SELECT DISTINCT admission_type_id, admission_type FROM staging.encounters_clean;
INSERT INTO analytics.admission_sources (admission_source_id, description) SELECT DISTINCT admission_source_id, admission_source FROM staging.encounters_clean;
INSERT INTO analytics.discharge_types (discharge_disposition_id, description) SELECT DISTINCT discharge_disposition_id, discharge_disposition FROM staging.encounters_clean;

INSERT INTO analytics.encounters (encounter_id, patient_nbr, age, gender, race, admission_type_id, admission_source_id, discharge_disposition_id, time_in_hospital, num_lab_procedures, num_procedures, num_medications, number_outpatient, number_emergency, number_inpatient, diag_1, diag_2, diag_3, number_diagnoses, readmitted, age_group, readmitted_30d, previous_visits, previous_inpatient_flag, lab_procedures_per_day)
SELECT encounter_id, patient_nbr, age, gender, race, admission_type_id, admission_source_id, discharge_disposition_id, time_in_hospital, num_lab_procedures, num_procedures, num_medications, number_outpatient, number_emergency, number_inpatient, diag_1, diag_2, diag_3, number_diagnoses, readmitted, age_group, readmitted_30d, previous_visits, previous_inpatient_flag, lab_procedures_per_day
FROM staging.encounters_clean;
