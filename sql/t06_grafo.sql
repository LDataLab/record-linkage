SET ROLE several_db_rw;

-- =========================================================
-- RECORD LINKAGE: COMPONENTES CONECTADAS
-- A partir de rl.filtered_edges
-- =========================================================

-- ---------------------------------------------------------
-- 1. Grafo de aristas
-- ---------------------------------------------------------

DROP TABLE IF EXISTS rl.candidate_graph_edges;

CREATE TABLE rl.candidate_graph_edges AS
SELECT
    node_left,
    node_right,
    match_score
FROM rl.filtered_edges;

CREATE INDEX idx_candidate_graph_edges_left
ON rl.candidate_graph_edges (node_left);

CREATE INDEX idx_candidate_graph_edges_right
ON rl.candidate_graph_edges (node_right);

-- ---------------------------------------------------------
-- 2. Nodos del grafo
-- Cada nodo empieza con su propia etiqueta
-- ---------------------------------------------------------

DROP TABLE IF EXISTS rl.graph_nodes;

CREATE TABLE rl.graph_nodes AS
SELECT
    node_left AS node_id,
    node_left AS component_label
FROM rl.candidate_graph_edges

UNION

SELECT
    node_right AS node_id,
    node_right AS component_label
FROM rl.candidate_graph_edges;

CREATE INDEX idx_graph_nodes_id
ON rl.graph_nodes (node_id);

CREATE INDEX idx_graph_nodes_label
ON rl.graph_nodes (component_label);

-- ---------------------------------------------------------
-- 3. Propagación de etiquetas
-- Cada nodo adopta la etiqueta mínima de sus vecinos
-- ---------------------------------------------------------

DO $$
DECLARE
    changed_rows integer := 1;
    iteration_count integer := 0;
BEGIN
    WHILE changed_rows > 0 AND iteration_count < 50 LOOP

        WITH label_updates AS (
            SELECT DISTINCT
                n.node_id,
                LEAST(
                    n.component_label,
                    CASE
                        WHEN e.node_left = n.node_id THEN neighbor.component_label
                        ELSE neighbor.component_label
                    END
                ) AS new_component_label
            FROM rl.graph_nodes AS n
            JOIN rl.candidate_graph_edges AS e
                ON e.node_left = n.node_id
                OR e.node_right = n.node_id
            JOIN rl.graph_nodes AS neighbor
                ON neighbor.node_id = CASE
                    WHEN e.node_left = n.node_id THEN e.node_right
                    ELSE e.node_left
                END
            WHERE neighbor.component_label < n.component_label
        )

        UPDATE rl.graph_nodes AS n
        SET component_label = u.new_component_label
        FROM label_updates AS u
        WHERE n.node_id = u.node_id;

        GET DIAGNOSTICS changed_rows = ROW_COUNT;
        iteration_count := iteration_count + 1;

        RAISE NOTICE 'Iteration %, changed % nodes', iteration_count, changed_rows;
    END LOOP;
END $$;

-- ---------------------------------------------------------
-- 4. Membresía de nodos en componentes
-- ---------------------------------------------------------

DROP TABLE IF EXISTS rl.entity_members;

CREATE TABLE rl.entity_members AS
SELECT
    component_label AS component_id,
    node_id AS person_id
FROM rl.graph_nodes;

CREATE INDEX idx_entity_members_component
ON rl.entity_members (component_id);

CREATE INDEX idx_entity_members_person
ON rl.entity_members (person_id);

-- ---------------------------------------------------------
-- 5. Resumen de componentes
-- ---------------------------------------------------------

DROP TABLE IF EXISTS rl.entity_components;

CREATE TABLE rl.entity_components AS
SELECT
    component_id,
    COUNT(*) AS component_size,
    ARRAY_AGG(person_id ORDER BY person_id) AS component_members
FROM rl.entity_members
GROUP BY component_id
ORDER BY component_size DESC, component_id;




