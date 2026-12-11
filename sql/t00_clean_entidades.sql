CREATE SCHEMA IF NOT EXISTS clean;

DROP TABLE IF EXISTS clean.entidades_rl;

CREATE TABLE clean.entidades_rl AS
WITH base AS (
    SELECT
        id AS original_id,
        nombre AS name,
        primer_apellido AS first_surname,
        segundo_apellido AS second_surname,
        fecha_nacimiento
    FROM raw.entidades_rl
),
parsed AS (
    SELECT
        original_id,
        name,
        first_surname,
        second_surname,
        CASE
            WHEN fecha_nacimiento IS NULL OR BTRIM(fecha_nacimiento) = '' THEN NULL
            WHEN fecha_nacimiento ~ '^\d{2}/\d{2}/\d{4}$'
                THEN TO_DATE(fecha_nacimiento, 'DD/MM/YYYY')
            WHEN fecha_nacimiento ~ '^\d{4}/\d{2}/\d{2}$'
                THEN TO_DATE(fecha_nacimiento, 'YYYY/MM/DD')
            ELSE NULL
        END AS birth_date
    FROM base
)
SELECT
    name,
    first_surname,
    second_surname,
    CASE
        WHEN birth_date IS NULL THEN NULL
        ELSE EXTRACT(YEAR FROM AGE(CURRENT_DATE, birth_date))::INT
    END AS age,
    CURRENT_DATE AS capture_date,
    original_id
FROM parsed;
