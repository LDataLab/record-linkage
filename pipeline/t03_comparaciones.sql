-- Calcular similitudes y comparaciones sobre los pares candidatos

DROP TABLE IF EXISTS raw.resultados_bloqueo_nombre_apellido;
CREATE TABLE raw.resultados_bloqueo_nombre_apellido AS
SELECT 
    p.left_id,
    p.right_id,

    -- Similitud de nombres
    compare_names(i1.full_name, i2.full_name) AS trigram_sim,
    levenshtein_normalizada(i1.full_name, i2.full_name) AS lev_sim,

    -- Comparación de género
    gender_comp(i1.gender, i2.gender) AS same_gender,

    -- Diferencia de edad aproximada (en años)
    birth_date_comp(
        birth_date_transformation(i1.age, i1.capture_date),
        birth_date_transformation(i2.age, i2.capture_date)
    ) AS edad_diff
FROM raw.pares_bloqueo_nombre_apellido p
JOIN raw.tabla_para_bloqueo i1 ON p.left_id = i1.id
JOIN raw.tabla_para_bloqueo i2 ON p.right_id = i2.id;

-- Ejemplo de consulta: obtener pares candidatos más probables
-- SELECT * FROM raw.resultados_bloqueo_nombre_apellido
-- WHERE trigram_sim > 0.7 AND same_gender = true AND edad_diff <= 2;

