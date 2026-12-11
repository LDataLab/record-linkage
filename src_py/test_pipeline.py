"""
Script para probar el pipeline con una muestra de datos.
"""

import pandas as pd
from prepare_data import prepare_entidades_data
from run_pipeline import run_record_linkage_pipeline

if __name__ == "__main__":
    print("=" * 70)
    print("PRUEBA DEL PIPELINE CON MUESTRA DE DATOS")
    print("=" * 70)

    # Cargar y preparar datos
    print("\n1. Cargando entidades.csv...")
    df_entidades_full = prepare_entidades_data(csv_path="../data/entidades.csv")
    print(f"   ✓ {len(df_entidades_full)} registros cargados")

    # Tomar una muestra de 500 registros
    print("\n2. Tomando muestra de 500 registros...")
    df_sample = df_entidades_full.sample(n=500, random_state=42).reset_index(drop=True)
    print(f"   ✓ Muestra lista: {len(df_sample)} registros")

    # Mostrar primeros registros
    print("\n3. Primeros registros de la muestra:")
    print(df_sample.head())

    # Ejecutar pipeline
    print("\n4. Ejecutando pipeline...")
    results = run_record_linkage_pipeline(df_sample, k=3, tau=0.95)

    # Mostrar resultados
    print("\n" + "=" * 70)
    print("RESULTADOS DEL PIPELINE")
    print("=" * 70)

    print("\nBlocking base:")
    print(f"  Total de registros: {len(results['blocking_base'])}")
    print(results['blocking_base'].head(3))

    print("\nBlocking candidate pairs:")
    print(f"  Total de pares candidatos: {len(results['blocking_candidate_pairs'])}")
    if len(results['blocking_candidate_pairs']) > 0:
        print(results['blocking_candidate_pairs'].head(3))

    print("\nComparison features:")
    print(f"  Total de comparaciones: {len(results['comparison_features'])}")
    if len(results['comparison_features']) > 0:
        print(results['comparison_features'].head(3))

    print("\nMatch scores:")
    print(f"  Total de scores: {len(results['match_scores'])}")
    if len(results['match_scores']) > 0:
        high_scores = results['match_scores'][results['match_scores']['match_score'] >= 0.85]
        print(f"  Pares con score >= 0.85: {len(high_scores)}")
        if len(high_scores) > 0:
            print(results['match_scores'].head(3))

    print("\nFiltered edges:")
    print(f"  Total de aristas filtradas: {len(results['filtered_edges'])}")
    if len(results['filtered_edges']) > 0:
        print(results['filtered_edges'].head(3))

    print("\nEntity members:")
    print(f"  Total de miembros: {len(results['entity_members'])}")
    if len(results['entity_members']) > 0:
        print(results['entity_members'].head(3))

    print("\nEntity components:")
    print(f"  Total de componentes: {len(results['entity_components'])}")
    if len(results['entity_components']) > 0:
        print(results['entity_components'].head(3))
        print(f"\n  Resumen:")
        print(f"    - Componentes totales: {len(results['entity_components'])}")
        print(f"    - Nodos en componentes: {results['entity_components']['component_size'].sum()}")
        print(f"    - Componente más grande: {results['entity_components']['component_size'].max()}")
        print(f"    - Componentes con size > 1: {(results['entity_components']['component_size'] > 1).sum()}")

    print("\n" + "=" * 70)
    print("✓ Prueba completada exitosamente")
    print("=" * 70)
