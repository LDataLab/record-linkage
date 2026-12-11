\set src_table rl.match_scores
\set k 3
\set tau 0.95

DROP TABLE IF EXISTS rl.filtered_edges;

CREATE TABLE rl.filtered_edges AS
WITH edges AS (
    SELECT
        left_person_id AS node_left,
        right_person_id AS node_right,
        match_score
    FROM :src_table
    WHERE match_score >= :tau

    UNION ALL

    SELECT
        right_person_id AS node_left,
        left_person_id AS node_right,
        match_score
    FROM :src_table
    WHERE match_score >= :tau
),
ranked_edges AS (
    SELECT
        node_left,
        node_right,
        match_score,
        ROW_NUMBER() OVER (
            PARTITION BY node_left
            ORDER BY match_score DESC
        ) AS neighbor_rank
    FROM edges
),
top_k_edges AS (
    SELECT
        node_left,
        node_right,
        match_score
    FROM ranked_edges
    WHERE neighbor_rank <= :k
),
mutual_edges AS (
    SELECT
        a.node_left,
        a.node_right,
        a.match_score
    FROM top_k_edges AS a
    JOIN top_k_edges AS b
        ON a.node_left = b.node_right
       AND a.node_right = b.node_left
)
SELECT *
FROM mutual_edges
ORDER BY node_left, node_right;
