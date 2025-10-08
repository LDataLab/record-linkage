from collections import defaultdict, deque
from itertools import islice
import pandas as pd

def print_bonito_dic(diccionario, cuantos_ver):
	    for clave, valor in islice(diccionario.items(), cuantos_ver):
			        print(clave, valor)

def grafo_dfs(df_grafo, cuantos_ver=25, verbose=False, undirected=True):
	    # --- Construir grafo como lista de adyacencia ---
    adj = defaultdict(set)
    for n1, n2 in df_grafo[['n1', 'n2']].itertuples(index=False):
		        adj[n1].add(n2)
        if undirected:
			            adj[n2].add(n1)
    for n in set(df_grafo['n1']).union(set(df_grafo['n2'])):
		        adj[n]  # "tocar" la clave para crearla si no existe

    if verbose:
		        print('Grafo (primeros nodos):\n')
        print_bonito_dic({k: sorted(v) for k, v in adj.items()}, cuantos_ver)


    # --- Recorrido BFS para encontrar componentes ---
    visited = set()
    components = []
    for start in adj.keys():
		        if start in visited:
					            continue
        comp = set()
        q = deque([start])
        visited.add(start)
        while q:
			            u = q.popleft()
            comp.add(u)
            for v in adj[u]:
				                if v not in visited:
									                    visited.add(v)
                    q.append(v)
        components.append(comp)

    if verbose:
		        print('\nComponentes conectadas (muestra):')
        for i, c in enumerate(components[:cuantos_ver], 1):
			            vista = f"{sorted(c)[:10]}{' ...' if len(c) > 10 else ''}"
            print(f'{i}: {vista}')

    print('\nTotal de nodos conectados en el grafo:', sum(len(c) for c in components))
    print('Componentes únicas:', len(components))

    # --- Crear DataFrame con componentes ---
    components_sorted = sorted(
			        (frozenset(c) for c in components),
					        key=lambda c: (-len(c), min(c))
							    )
    rows = []
    for match_id, comp in enumerate(components_sorted, 1):
		        for node in comp:
					            rows.append((match_id, node))
    matches_df = pd.DataFrame(rows, columns=['match', 'id_involved'])

    # --- Estadísticas rápidas ---
    conteos = matches_df.match.value_counts()
    print('\nTop componentes más grandes:')
    print(conteos.head(cuantos_ver))
    print('\nDistribución de tamaños de componentes:')
    print(conteos.value_counts().sort_index())

    return matches_df



