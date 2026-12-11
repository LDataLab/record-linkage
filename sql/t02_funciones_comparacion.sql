SET ROLE several_db_rw;

-- =========================================================
-- RECORD LINKAGE: FUNCIONES DE COMPARACIÓN
-- =========================================================

-- Extensiones útiles
-- CREATE EXTENSION IF NOT EXISTS unaccent;
-- CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
-- CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- =========================================================
-- 1. Limpieza de texto
-- =========================================================

DROP FUNCTION IF EXISTS rl.clean_text(text);

CREATE FUNCTION rl.clean_text(input_text text)
RETURNS text AS $$
BEGIN
    RETURN regexp_replace(
        trim(unaccent(lower(coalesce(input_text, '')))),
        '[^a-zñü ]',
        '',
        'g'
    );
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- 2. Similitud trigram entre nombres
-- =========================================================

DROP FUNCTION IF EXISTS rl.compare_names_trigram(text, text);

CREATE FUNCTION rl.compare_names_trigram(name_left text, name_right text)
RETURNS real AS $$
BEGIN
    RETURN similarity(
        rl.clean_text(name_left),
        rl.clean_text(name_right)
    );
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- 3. Similitud Levenshtein normalizada
-- =========================================================

DROP FUNCTION IF EXISTS rl.compare_names_levenshtein(text, text);

CREATE FUNCTION rl.compare_names_levenshtein(text_left text, text_right text)
RETURNS real AS $$
DECLARE
    clean_left text;
    clean_right text;
    max_length integer;
BEGIN
    clean_left := rl.clean_text(text_left);
    clean_right := rl.clean_text(text_right);

    max_length := greatest(length(clean_left), length(clean_right));

    RETURN CASE
        WHEN max_length = 0 THEN 1
        ELSE 1 - (
            levenshtein(clean_left, clean_right)::real / max_length
        )
    END;
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- 4. Comparación de género
-- Regresa TRUE si coinciden, o si alguno es NI o NULL
-- =========================================================

DROP FUNCTION IF EXISTS rl.compare_gender(char(2), char(2));

CREATE FUNCTION rl.compare_gender(gender_left char(2), gender_right char(2))
RETURNS boolean AS $$
BEGIN
    RETURN CASE
        WHEN gender_left IS NULL OR gender_right IS NULL THEN true
        WHEN gender_left = 'NI' OR gender_right = 'NI' THEN true
        WHEN gender_left = gender_right THEN true
        ELSE false
    END;
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- 5. Edad + fecha de captura -> fecha de nacimiento aproximada
-- =========================================================

DROP FUNCTION IF EXISTS rl.estimate_birth_date(smallint, date);

CREATE FUNCTION rl.estimate_birth_date(age_years smallint, capture_date date)
RETURNS date AS $$
BEGIN
    RETURN CASE
        WHEN age_years IS NULL OR capture_date IS NULL THEN NULL
        ELSE (capture_date - (age_years || ' years')::interval)::date
    END;
END;
$$ LANGUAGE plpgsql;

-- =========================================================
-- 6. Diferencia en años entre fechas de nacimiento aproximadas
-- Si falta alguna fecha, regresa 100 como valor centinela
-- =========================================================

DROP FUNCTION IF EXISTS rl.compare_birth_date(date, date);

CREATE FUNCTION rl.compare_birth_date(birth_date_left date, birth_date_right date)
RETURNS smallint AS $$
BEGIN
    RETURN CASE
        WHEN birth_date_left IS NULL OR birth_date_right IS NULL THEN 100::smallint
        ELSE abs(extract(year from age(birth_date_left, birth_date_right)))::smallint
    END;
END;
$$ LANGUAGE plpgsql;
