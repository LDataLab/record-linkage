SET ROLE several_db_rw;

-- =========================================================
-- RECORD LINKAGE: COMPARACIÓN DE PARES CANDIDATOS
-- =========================================================

DROP TABLE IF EXISTS rl.comparison_features;

CREATE TABLE rl.comparison_features AS
SELECT
    p.left_person_id,
    p.right_person_id,

    -- Comparación de nombres
    rl.compare_names_trigram(b1.full_name_clean, b2.full_name_clean) AS name_trigram_score,
    rl.compare_names_levenshtein(b1.full_name_clean, b2.full_name_clean) AS name_levenshtein_score,

    -- Comparación de género
    rl.compare_gender(b1.gender, b2.gender) AS gender_match,

    -- Diferencia en años entre fechas de nacimiento aproximadas
    rl.compare_birth_date(
        rl.estimate_birth_date(b1.age, b1.capture_date),
        rl.estimate_birth_date(b2.age, b2.capture_date)
    ) AS birth_date_difference
FROM rl.blocking_candidate_pairs AS p
JOIN rl.blocking_base AS b1
    ON p.left_person_id = b1.person_id
JOIN rl.blocking_base AS b2
    ON p.right_person_id = b2.person_id;

-- Ejemplo de consulta:
-- SELECT *
-- FROM rl.comparison_features
-- WHERE name_trigram_score > 0.7
--   AND gender_match = true
--   AND birth_date_difference <= 2;
