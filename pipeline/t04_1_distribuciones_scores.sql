e hace en 22 minutos
set role conju_zac_rw;

create schema if not exists record_linkage;

DROP TABLE IF EXISTS record_linkage.distribucion_scores;

CREATE TABLE IF NOT EXISTS record_linkage.distribucion_scores (
  nombre_tabla TEXT,
  tipo bloqueos_scores.tipo_bloqueo,
  decil_bin INTEGER,
  cantidad INTEGER
);


DO $$
DECLARE
  rec RECORD;
BEGIN
  FOR rec IN
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'bloqueos_scores'
      AND table_name LIKE 'resultados\_%' ESCAPE '\'
      AND table_name NOT IN ('resultados_curp','resultados_rfc')
  LOOP
    EXECUTE format(
      $f$
      INSERT INTO record_linkage.distribucion_scores (nombre_tabla, tipo, decil_bin, cantidad)
      SELECT
        %L AS nombre_tabla,
        tipo,
        FLOOR(score * 10)::int AS decil_bin,
        COUNT(*) AS cantidad
      FROM bloqueos_scores.%I
      GROUP BY tipo, decil_bin
      ORDER BY tipo, decil_bin
      $f$,
      rec.table_name, rec.table_name
    );
    RAISE NOTICE 'Distribución insertada para tabla %', rec.table_name;
  END LOOP;
END
$$;


DROP TABLE IF NOT EXISTS record_linkage.distribucion_scores_curp;
CREATE TABLE IF NOT EXISTS record_linkage.distribucion_scores_curp (
  decil_bin INTEGER,
  cantidad INTEGER
);
insert into record_linkage.distribucion_scores_curp (decil_bin, cantidad)
select
	floor(score * 10)::int as decil_bin,
    count(*) as cantidad
from bloqueos_scores.resultados_curp
group by  decil_bin
order by  decil_bin ;


DROP TABLE IF NOT EXISTS record_linkage.distribucion_scores_rfc;
CREATE TABLE IF NOT EXISTS record_linkage.distribucion_scores_rfc (
  decil_bin INTEGER,
  cantidad INTEGER
);

insert into record_linkage.distribucion_scores_rfc (decil_bin, cantidad)
select
	floor(score * 10)::int as decil_bin,
    count(*) as cantidad
from bloqueos_scores.resultados_rfc
group by  decil_bin
order by  decil_bin ;



