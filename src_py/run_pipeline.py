import pandas as pd

from prepare_data import prepare_entidades_data
from t01_bloqueo import run_blocking
from t03_comparaciones import run_comparison_features
from t04_creacion_score import run_match_scores
from t05_scores_cercanos import run_filtered_edges
from t06_grafo import run_graph_components


def run_record_linkage_pipeline(df_involved: pd.DataFrame, k: int = 3, tau: float = 0.95) -> dict:
    """
    Corre todo el pipeline de record linkage usando los módulos ya separados.

    Parámetros
    ----------
    df_involved : pandas.DataFrame
        DataFrame con columnas:
        - name
        - first_surname
        - second_surname
        - gender
        - age
        - capture_date

    k : int, default=3
        Número máximo de vecinos por nodo.

    tau : float, default=0.95
        Umbral mínimo de score para conservar una arista.

    Regresa
    -------
    dict
        Diccionario con resultados intermedios y finales.
    """

    # -----------------------------------------------------
    # 1. Bloqueo
    # -----------------------------------------------------
    blocking_results = run_blocking(df_involved)

    blocking_base = blocking_results["blocking_base"]
    blocking_candidate_pairs = blocking_results["blocking_candidate_pairs"]

    # -----------------------------------------------------
    # 2. Comparaciones
    # -----------------------------------------------------
    comparison_features = run_comparison_features(
        blocking_candidate_pairs=blocking_candidate_pairs,
        blocking_base=blocking_base,
    )

    # -----------------------------------------------------
    # 3. Score final
    # -----------------------------------------------------
    match_scores = run_match_scores(comparison_features)

    # -----------------------------------------------------
    # 4. Filtrado de aristas
    # -----------------------------------------------------
    filtered_edges = run_filtered_edges(
        match_scores=match_scores,
        k=k,
        tau=tau,
    )

    # -----------------------------------------------------
    # 5. Componentes conectadas
    # -----------------------------------------------------
    graph_results = run_graph_components(filtered_edges)

    entity_members = graph_results["entity_members"]
    entity_components = graph_results["entity_components"]

    return {
        "blocking_base": blocking_base,
        "blocking_candidate_pairs": blocking_candidate_pairs,
        "comparison_features": comparison_features,
        "match_scores": match_scores,
        "filtered_edges": filtered_edges,
        "entity_members": entity_members,
        "entity_components": entity_components,
    }


if __name__ == "__main__":
    # Cargar y preparar datos de entidades.csv
    print("=" * 70)
    print("EJECUTANDO PIPELINE DE RECORD LINKAGE")
    print("=" * 70)
    print("\nCargando y preparando datos de entidades.csv...")
    df_entidades = prepare_entidades_data(csv_path="../data/entidades.csv")
    print(f"✓ {len(df_entidades)} registros cargados\n")

    print("Ejecutando pipeline...")
    results = run_record_linkage_pipeline(df_entidades, k=3, tau=0.95)

    print("\n" + "=" * 70)
    print("RESULTADOS DEL PIPELINE")
    print("=" * 70)

    print(f"\nBlocking base: {len(results['blocking_base'])} registros")
    print(results["blocking_base"].head(3))

    print(f"\nBlocking candidate pairs: {len(results['blocking_candidate_pairs'])} pares")
    print(results["blocking_candidate_pairs"].head(3))

    print(f"\nComparison features: {len(results['comparison_features'])} comparaciones")
    print(results["comparison_features"].head(3))

    print(f"\nMatch scores: {len(results['match_scores'])} scores")
    high_scores = results["match_scores"][results["match_scores"]["match_score"] >= 0.95]
    print(f"  → Pares con score >= 0.95: {len(high_scores)}")
    print(results["match_scores"].head(3))

    print(f"\nFiltered edges: {len(results['filtered_edges'])} aristas")
    print(results["filtered_edges"].head(3))

    print(f"\nEntity members: {len(results['entity_members'])} miembros")
    print(results["entity_members"].head(3))

    print(f"\nEntity components: {len(results['entity_components'])} componentes")
    entity_comp = results['entity_components']
    print(f"  → Componentes totales: {len(entity_comp)}")
    print(f"  → Nodos en componentes: {entity_comp['component_size'].sum()}")
    print(f"  → Tamaño máximo: {entity_comp['component_size'].max()}")
    print(f"  → Componentes con size > 1: {(entity_comp['component_size'] > 1).sum()}")
    print(entity_comp.head(3))

    print("\n" + "=" * 70)
    print("✓ Pipeline completado exitosamente")
    print("=" * 70)
