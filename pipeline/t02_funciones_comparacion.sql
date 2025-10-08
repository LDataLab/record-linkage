set role aprendizaje_rw;

-- Función de limpieza de texto
DROP FUNCTION IF EXISTS clean_text_record_linkage(text);
CREATE FUNCTION clean_text_record_linkage(cadena text) RETURNS text AS $$
BEGIN
    RETURN regexp_replace(
               trim(unaccent(lower(cadena))),
               '[^a-zñü ]', '', 'g'
           );
END;
$$ LANGUAGE plpgsql;

-- Función de similitud trigram
DROP FUNCTION IF EXISTS compare_names(text, text);
CREATE FUNCTION compare_names(nombre1 text, nombre2 text) RETURNS real AS $$
BEGIN
    RETURN similarity(clean_text_record_linkage(nombre1),
                      clean_text_record_linkage(nombre2));
END;
$$ LANGUAGE plpgsql;

-- Función de similitud Levenshtein normalizada
DROP FUNCTION IF EXISTS levenshtein_normalizada(text, text);
CREATE FUNCTION levenshtein_normalizada(cadena1 text, cadena2 text) RETURNS real AS $$
BEGIN
    RETURN CASE 
             WHEN length(cadena1) = 0 AND length(cadena2) = 0 THEN 1
             ELSE 1 - (
                 levenshtein(
                     clean_text_record_linkage(cadena1),
                     clean_text_record_linkage(cadena2)
                 )::real
                 / greatest(length(cadena1), length(cadena2))
             )
           END;
END;
$$ LANGUAGE plpgsql;

-- Función de comparación de género
DROP FUNCTION IF EXISTS gender_comp(char(2), char(2));
CREATE FUNCTION gender_comp(gend1 char(2), gend2 char(2)) RETURNS boolean AS $$
BEGIN
    RETURN CASE 
        WHEN gend1 = gend2 OR gend1 = 'NI' OR gend2 = 'NI' OR gend1 IS NULL OR gend2 IS NULL 
        THEN true
        ELSE false
    END;
END;
$$ LANGUAGE plpgsql;

-- Función para transformar edad en fecha de nacimiento aproximada
DROP FUNCTION IF EXISTS birth_date_transformation(smallint,date);
CREATE FUNCTION birth_date_transformation(edad smallint, fecha_captura date) 
RETURNS date AS $$
BEGIN
    RETURN CASE 
        WHEN edad IS NULL OR fecha_captura IS NULL THEN NULL
        ELSE (fecha_captura - (edad || ' years')::INTERVAL)::date
    END;
END;
$$ LANGUAGE plpgsql;

-- Función para comparar fechas de nacimiento aproximadas
DROP FUNCTION IF EXISTS birth_date_comp(date ,date);
CREATE FUNCTION birth_date_comp(birth_date1 date, birth_date2 date) 
RETURNS smallint AS $$
BEGIN
    RETURN CASE 
        WHEN birth_date1 IS NULL OR birth_date2 IS NULL THEN 100::smallint
        ELSE abs(EXTRACT(YEAR FROM AGE(birth_date1, birth_date2)))::smallint
    END;
END;
$$ LANGUAGE plpgsql;

