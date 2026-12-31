CREATE OR REPLACE VIEW analytics.v_encounters AS
SELECT e.*, a.description AS admission_type,
       s.description AS admission_source, d.description AS discharge_disposition
FROM analytics.encounters AS e
LEFT JOIN analytics.admission_types AS a ON e.admission_type_id = a.admission_type_id
LEFT JOIN analytics.admission_sources AS s ON e.admission_source_id = s.admission_source_id
LEFT JOIN analytics.discharge_types AS d ON e.discharge_disposition_id = d.discharge_disposition_id;
