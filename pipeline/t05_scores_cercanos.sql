\set src_table tmp.pares_curps
\set k 3
\set tau 0.95

drop table if exists tmp.scores_cercanos;

create table tmp.scores_cercanos as
with edges as (
	select 
		id_left  as n1, 
		id_right as n2, 
		score
  	from :src_table
  	where score >= :tau
	union all
  	select 
		id_right as n1, 
		id_left  as n2, 
	score
	from :src_table
  	where score >= :tau
),
ranked as (
	select
    	n1, 
		n2, 
		score,
    	row_number() over (partition by n1 order by score desc) as rk
  	from edges
),
top_k as (
    select n1, n2, score
    from ranked
    where rk <= :k
),
-- aristas mutuas: ambas direcciones están en el top-k
mutual as (
    select
        a.n1,
        a.n2,
        a.score
    from top_k a
    join top_k b
      on a.n1 = b.n2 and a.n2 = b.n1
)
select * from mutual order by 1,2;

