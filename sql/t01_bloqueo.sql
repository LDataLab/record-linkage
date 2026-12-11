SET ROLE several_db_rw;

-- =========================================================
-- RECORD LINKAGE: BLOQUEO
-- genera pares candidatos dentro de cada bloque.
-- =========================================================

-- Extensiones útiles
-- Descomenta estas líneas cuando tengas permisos para crearlas
-- CREATE EXTENSION IF NOT EXISTS unaccent;
-- CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- CREATE SCHEMA IF NOT EXISTS rl;

-- =========================================================
-- 1. Tabla base para bloqueo
-- =========================================================

DROP TABLE IF EXISTS rl.blocking_base;

CREATE TABLE rl.blocking_base AS
SELECT
    ROW_NUMBER() OVER () AS person_id,
    LEFT(TRIM(unaccent(LOWER(i.name::text))), 1) AS first_letter_name,
    LEFT(TRIM(unaccent(LOWER(i.first_surname::text))), 1) AS first_letter_first_surname,
    unaccent(
        LOWER(
            CONCAT_WS(' ', i.name, i.first_surname, i.second_surname)
        )
    ) AS full_name_clean,
    i.gender,
    i.age,
    i.capture_date
FROM raw.entidades_rl AS i;

-- Índice para acelerar el bloqueo
CREATE INDEX idx_blocking_base_letters
ON rl.blocking_base (first_letter_name, first_letter_first_surname);

-- =========================================================
-- 2. Pares candidatos por bloqueo
-- =========================================================

DROP TABLE IF EXISTS rl.blocking_candidate_pairs;

CREATE TABLE rl.blocking_candidate_pairs AS
SELECT
    a.person_id AS left_person_id,
    b.person_id AS right_person_id,
    a.first_letter_name,
    a.first_letter_first_surname
FROM rl.blocking_base AS a
JOIN rl.blocking_base AS b
    ON a.first_letter_name = b.first_letter_name
   AND a.first_letter_first_surname = b.first_letter_first_surname
   AND a.person_id < b.person_id;

-- Índices para acelerar pasos posteriores
CREATE INDEX idx_blocking_pairs_left
ON rl.blocking_candidate_pairs (left_person_id);

CREATE INDEX idx_blocking_pairs_right
ON rl.blocking_candidate_pairs (right_person_id);

