SELECT COUNT(*) AS encounters,
       COUNT(DISTINCT patient_nbr) AS patients,
       SUM(time_in_hospital) AS hospital_days,
       COUNT(*) FILTER (WHERE discharge_disposition_id NOT IN ('11','13','14','19','20')) AS eligible,
       SUM(readmitted_30d) FILTER (WHERE discharge_disposition_id NOT IN ('11','13','14','19','20')) AS early
FROM analytics.v_encounters;

SELECT 'patients' AS relation, COUNT(*) AS rows FROM analytics.patients
UNION ALL SELECT 'admission_types', COUNT(*) FROM analytics.admission_types
UNION ALL SELECT 'admission_sources', COUNT(*) FROM analytics.admission_sources
UNION ALL SELECT 'discharge_types', COUNT(*) FROM analytics.discharge_types
UNION ALL SELECT 'encounters', COUNT(*) FROM analytics.encounters;

SELECT conname FROM pg_constraint
WHERE conrelid = 'analytics.encounters'::regclass AND contype = 'f'
ORDER BY conname;
