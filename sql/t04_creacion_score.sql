SET ROLE several_db_rw;

-- =========================================================
-- RECORD LINKAGE: SCORE FINAL
-- A partir de rl.comparison_features
-- =========================================================

DROP TABLE IF EXISTS rl.match_scores;

CREATE TABLE rl.match_scores AS
SELECT
    left_person_id,
    right_person_id,

    -- Score final entre 0 y 1
    (
        0.45 * COALESCE(name_trigram_score, 0)::double precision
      + 0.45 * COALESCE(name_levenshtein_score, 0)::double precision
      + 0.05 * (COALESCE(gender_match, false)::int)
      + CASE
            WHEN COALESCE(birth_date_difference, 100) = 0 THEN 0.05
            WHEN COALESCE(birth_date_difference, 100) <= 1 THEN 0.03
            ELSE 0
        END
    )::numeric(5,4) AS match_score

FROM rl.comparison_features;


-- Ejemplo de consulta

-- Pares con score alto
-- Ajusta el umbral según lo que quieras mostrar en clase

SELECT *
FROM rl.match_scores
WHERE match_score >= 0.85
ORDER BY match_score DESC;


-- Score junto con las varaibles de comparación


SELECT
    c.left_person_id,
    c.right_person_id,
    c.name_trigram_score,
    c.name_levenshtein_score,
    c.gender_match,
    c.birth_date_difference,
    s.match_score
FROM rl.comparison_features AS c
JOIN rl.match_scores AS s
    ON c.left_person_id = s.left_person_id
   AND c.right_person_id = s.right_person_id
ORDER BY s.match_score DESC;
