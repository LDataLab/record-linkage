from collections import defaultdict
import pandas as pd

def grafo_dsu(df_grafo, cuantos_ver=25, verbose=False):
    parent = dict()
    rank = dict()

    def find(x):
        # Inicializa si no se ha visto antes
        if x not in parent:
            parent[x] = x
            rank[x] = 0
        # Path compression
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
        else:
            parent[root_y] = root_x
            if rank[root_x] == rank[root_y]:
                rank[root_x] += 1

    # Aplicar union-find a todas las aristas
    for _, row in df_grafo.iterrows():
        union(row['n1'], row['n2'])

    # Agrupar nodos por su raíz
    grupos = defaultdict(set)
    for nodo in set(df_grafo['n1']).union(df_grafo['n2']):
        root = find(nodo)
        grupos[root].add(nodo)

    if verbose:
        print('\n Componentes conectadas (muestra):')
        for i, (k, v) in enumerate(grupos.items()):
            if i >= cuantos_ver: break
            print(f"{k}: {v}")
            
    print('Total de componentes únicas:', len(grupos))

    # Crear el DataFrame de salida
    matches_df = pd.DataFrame({'id_involved': list(grupos.values())})
    matches_df['id_involved'] = matches_df['id_involved'].apply(list)
    matches_df['match'] = matches_df.index + 1
    matches_df = matches_df[['match', 'id_involved']].explode('id_involved')

    # Estadísticas rápidas
    conteos = matches_df.match.value_counts()

    print('\n Top componentes más frecuentes:')
    print(conteos.head(cuantos_ver))
    print('\n Distribución de tamaños de componentes:')
    print(conteos.value_counts().sort_index())

    return matches_df
