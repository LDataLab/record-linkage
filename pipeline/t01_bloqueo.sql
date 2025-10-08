-- Extensiones necesarias
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch; -- para levenshtein
CREATE EXTENSION IF NOT EXISTS pg_trgm;       -- para similarity



-- Limpieza y normalización y tabla base para bloqueo
DROP TABLE IF EXISTS raw.tabla_para_bloqueo;
CREATE TABLE raw.tabla_para_bloqueo AS 
SELECT
    i.id_involved::INT AS id,
    LEFT(TRIM(unaccent(lower(i.name::text))), 1) AS primera_letra_nombre,
    LEFT(TRIM(unaccent(lower(i.first_surname::text))), 1) AS primera_letra_primer_apellido,
    unaccent(lower(concat_ws(' ', i.name, i.first_surname, i.second_surname))) AS full_name,
    i.gender,         -- asumimos que es char(2)
    i.age,            -- edad en años (smallint)
    i.capture_date    -- fecha de captura (date), para calcular fecha de nacimiento aproximada
FROM raw.involved AS i;

-- Índice compuesto para acelerar el bloqueo
CREATE INDEX idx_letras_nombre_apellido
ON raw.tabla_para_bloqueo (primera_letra_nombre, primera_letra_primer_apellido);

---- Bloqueo


-- Generar pares de candidatos por primera letra de nombre + apellido
DROP TABLE IF EXISTS raw.pares_bloqueo_nombre_apellido;
CREATE TABLE raw.pares_bloqueo_nombre_apellido AS
SELECT 
    t1.id AS left_id,
    t2.id AS right_id,
    t1.primera_letra_nombre,
    t1.primera_letra_primer_apellido
FROM raw.tabla_para_bloqueo t1
JOIN raw.tabla_para_bloqueo t2
  ON t1.primera_letra_nombre = t2.primera_letra_nombre
 AND t1.primera_letra_primer_apellido = t2.primera_letra_primer_apellido
 AND t1.id < t2.id; -- evita duplicados y auto-matches

-- Índices para acelerar joins posteriores
CREATE INDEX pares_left_ix  ON raw.pares_bloqueo_nombre_apellido(left_id);
CREATE INDEX pares_right_ix ON raw.pares_bloqueo_nombre_apellido(right_id);

