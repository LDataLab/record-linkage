set role conju_zac_rw;

create schema if not exists bloqueos_scores;
create type bloqueos_scores.tipo_bloqueo as enum ('nombre', 'apellido');

DO $$
DECLARE
  rec record;
  esquema_valor bloqueos_scores.tipo_bloqueo;
  expr text := $E$
    ( 0.15 * ((COALESCE(first_surname_comp_trg, 0)::double precision + COALESCE(first_surname_comp_lev, 0)::double precision) / 2.0)
    + 0.15 * ((COALESCE(second_surname_comp_trg, 0)::double precision + COALESCE(second_surname_comp_lev, 0)::double precision) / 2.0)
    + 0.15 * ((COALESCE(name_comp_trg, 0)::double precision + COALESCE(name_comp_lev, 0)::double precision) / 2.0)
    + 0.30 * ((COALESCE(full_name_comp_trg, 0)::double precision + COALESCE(full_name_comp_lev, 0)::double precision) / 2.0)
    + CASE
        WHEN COALESCE(birth_compa, 99) = 0 THEN 0.15
        WHEN COALESCE(birth_compa, 99) <= 1 THEN 0.05
        ELSE 0
      END
    + 0.02 * (COALESCE(gender_compa, false)::int)
    + 0.02 * (COALESCE(nationality_compa, false)::int)
    + 0.01 * (COALESCE(schooling_compa, false)::int)
    + 0.01 * (COALESCE(marital_status_compa, false)::int)
    + 0.02 * (COALESCE(ethnic_group_compa, false)::int)
    + 0.02 * (COALESCE(migrant_status_compa, false)::int)
    )::numeric(5,4)
  $E$;
BEGIN
  FOR rec IN
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_schema IN ('record_linkage_nombre', 'record_linkage_nombre_apellido')
      AND table_type = 'BASE TABLE'
      AND table_name LIKE 'resultados\_%' ESCAPE '\'
  LOOP
    BEGIN
      -- Determinar valor del ENUM
      esquema_valor := CASE rec.table_schema
        WHEN 'record_linkage_nombre' THEN 'nombre'
        WHEN 'record_linkage_nombre_apellido' THEN 'apellido'
        ELSE NULL
      END;

      -- Crear tabla si no existe
      EXECUTE format(
        'CREATE TABLE IF NOT EXISTS bloqueos_scores.%I (
           id_left TEXT,
           id_right TEXT,
           tipo bloqueos_scores.tipo_bloqueo,
           score NUMERIC(5,4)
         )',
         rec.table_name
      );

      -- Insertar los datos en la nueva tabla
      EXECUTE format(
        'INSERT INTO bloqueos_scores.%I (id_left, id_right, tipo, score)
         SELECT id_left, id_right, %L::bloqueos_scores.tipo_bloqueo AS tipo, %s AS score
         FROM %I.%I',
         rec.table_name, esquema_valor, expr, rec.table_schema, rec.table_name
      );

      RAISE NOTICE 'Unificada tabla %.% en bloqueos_scores.%', rec.table_schema, rec.table_name, rec.table_name;

    EXCEPTION
      WHEN OTHERS THEN
        RAISE WARNING 'Error procesando %.%: %', rec.table_schema, rec.table_name, SQLERRM;
    END;
  END LOOP;
END$$;


-- Cambiamos de lugar las tablas de curp y rfc
alter table record_linkage_nombre.resultados_rfc set schema bloqueos_scores;
alter table record_linkage_nombre.resultados_curp set schema bloqueos_scores;

-- OJO: se hace drop de los esquemas anteriores para tener espacio disponible
drop schema record_linkage_nombre cascade;
drop schema record_linkage_nombre_apellido cascade;


-- Score de curp y rfc
alter table bloqueos_scores.resultados_curp 
	add column score numeric(5,4);

update bloqueos_scores.resultados_curp  
	set score = (curp_comp_trg + curp_comp_lev) / 2.0;

alter table bloqueos_scores.resultados_rfc 
	add column score numeric(5,4);

update bloqueos_scores.resultados_rfc  
	set score = (rfc_comp_trg + rfc_comp_lev) / 2.0;

-- Igual hacemos drop de las columnas para ahorrar espacio
alter table bloqueos_scores.resultados_curp
	drop column curp_comp_trg,
	drop column curp_comp_lev;
 
alter table bloqueos_scores.resultados_rfc
	drop column rfc_comp_trg,
	drop column rfc_comp_lev;

-- Para que se libere realmente el espacio en la tabla
vacuum full bloqueos_scores.resultados_curp ;
vacuum full bloqueos_scores.resultados_rfc ;
 


