import pandas as pd
from collections import defaultdict, deque


def build_adjacency_from_edges(filtered_edges, undirected=True):
    """
    Construye una lista de adyacencia a partir de filtered_edges.

    Parámetros
    ----------
    filtered_edges : pandas.DataFrame
        DataFrame con columnas:
        - node_left
        - node_right

    undirected : bool
        Si True, agrega aristas en ambos sentidos.

    Regresa
    -------
    dict
        Diccionario nodo -> set(vecinos)
    """
    required = {"node_left", "node_right"}
    missing = required - set(filtered_edges.columns)
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}")

    adj = defaultdict(set)

    for left, right in filtered_edges[["node_left", "node_right"]].itertuples(index=False):
        adj[left].add(right)
        if undirected:
            adj[right].add(left)

    # Asegurar que todos los nodos aparezcan aunque no tengan vecinos
    all_nodes = set(filtered_edges["node_left"]).union(filtered_edges["node_right"])
    for node in all_nodes:
        adj[node]

    return dict(adj)


def find_components_dfs(adj):
    """
    Encuentra componentes conectadas usando DFS iterativo.
    """
    visited = set()
    components = []

    for start in sorted(adj):
        if start in visited:
            continue

        stack = [start]
        component = []

        while stack:
            node = stack.pop()   # DFS usa pop()
            if node in visited:
                continue

            visited.add(node)
            component.append(node)

            # sorted(..., reverse=True) para recorrido estable
            for neighbor in sorted(adj[node], reverse=True):
                if neighbor not in visited:
                    stack.append(neighbor)

        components.append(sorted(component))

    return components


def find_components_bfs(adj):
    """
    Encuentra componentes conectadas usando BFS.
    """
    visited = set()
    components = []

    for start in sorted(adj):
        if start in visited:
            continue

        queue = deque([start])
        visited.add(start)
        component = []

        while queue:
            node = queue.popleft()
            component.append(node)

            for neighbor in sorted(adj[node]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        components.append(sorted(component))

    return components


def find_components_dsu(filtered_edges):
    """
    Encuentra componentes conectadas usando Union-Find (DSU).
    """
    parent = {}
    rank = {}

    def find(x):
        if x not in parent:
            parent[x] = x
            rank[x] = 0
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    def union(x, y):
        root_x = find(x)
        root_y = find(y)

        if root_x == root_y:
            return

        if rank[root_x] < rank[root_y]:
            parent[root_x] = root_y
        elif rank[root_x] > rank[root_y]:
            parent[root_y] = root_x
        else:
            parent[root_y] = root_x
            rank[root_x] += 1

    for left, right in filtered_edges[["node_left", "node_right"]].itertuples(index=False):
        union(left, right)

    all_nodes = set(filtered_edges["node_left"]).union(filtered_edges["node_right"])

    groups = defaultdict(list)
    for node in all_nodes:
        groups[find(node)].append(node)

    components = [sorted(nodes) for nodes in groups.values()]
    components = sorted(components, key=lambda c: (-len(c), c[0]))

    return components


def format_components_output(components, blocking_base=None):
    """
    Convierte la lista de componentes en:
    - entity_members
    - entity_components
    """
    person_to_original = None
    if blocking_base is not None:
        required = {"person_id", "original_id"}
        missing = required - set(blocking_base.columns)
        if missing:
            raise ValueError(f"blocking_base no contiene columnas requeridas: {missing}")

        person_to_original = dict(
            zip(blocking_base["person_id"], blocking_base["original_id"])
        )

    component_rows = []
    member_rows = []

    for component_id, members in enumerate(components, start=1):
        row = {
            "component_id": component_id,
            "component_members": members,
            "component_size": len(members),
        }

        if person_to_original is not None:
            original_ids = [person_to_original.get(pid) for pid in members]
            row["component_members_original_id"] = original_ids
        else:
            original_ids = None

        component_rows.append(row)

        for i, person_id in enumerate(members):
            member_row = {
                "component_id": component_id,
                "person_id": person_id,
            }
            if original_ids is not None:
                member_row["original_id"] = original_ids[i]
            member_rows.append(member_row)

    entity_members = pd.DataFrame(member_rows)
    entity_components = pd.DataFrame(component_rows)

    if not entity_components.empty:
        entity_components = entity_components.sort_values(
            ["component_size", "component_id"],
            ascending=[False, True]
        ).reset_index(drop=True)

    return entity_members, entity_components


def build_connected_components(filtered_edges, blocking_base=None, method="dfs", undirected=True):
    """
    Encuentra componentes conectadas usando el método elegido.

    Parámetros
    ----------
    filtered_edges : pandas.DataFrame
        DataFrame con columnas:
        - node_left
        - node_right
        - match_score (opcional, no se usa para las componentes)

    blocking_base : pandas.DataFrame, optional
        DataFrame con person_id y original_id.

    method : str
        - "dfs"
        - "bfs"
        - "dsu"

    undirected : bool
        Si True, trata el grafo como no dirigido.

    Regresa
    -------
    tuple
        entity_members, entity_components
    """
    if filtered_edges.empty:
        empty_members = pd.DataFrame(columns=["component_id", "person_id"])
        empty_components = pd.DataFrame(columns=["component_id", "component_members", "component_size"])
        return empty_members, empty_components

    if method == "dsu":
        components = find_components_dsu(filtered_edges)
    else:
        adj = build_adjacency_from_edges(filtered_edges, undirected=undirected)

        if method == "dfs":
            components = find_components_dfs(adj)
        elif method == "bfs":
            components = find_components_bfs(adj)
        else:
            raise ValueError("method debe ser 'dfs', 'bfs' o 'dsu'")

    return format_components_output(components, blocking_base=blocking_base)


def run_graph_components(filtered_edges, blocking_base=None, method="dfs", undirected=True):
    """
    Wrapper para ejecutar el proceso completo.
    """
    entity_members, entity_components = build_connected_components(
        filtered_edges=filtered_edges,
        blocking_base=blocking_base,
        method=method,
        undirected=undirected,
    )

    return {
        "entity_members": entity_members,
        "entity_components": entity_components,
        "method": method,
        "total_components": entity_components["component_id"].nunique() if not entity_components.empty else 0,
    }