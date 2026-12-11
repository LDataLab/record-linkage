import pandas as pd
from record_linkage.src.t02_funciones_comparacion import (
    compare_names_trigram,
    compare_names_levenshtein,
    compare_birth_date,
    estimate_birth_date,
)


# =========================================================
# RECORD LINKAGE: COMPARACIÓN DE PARES CANDIDATOS
# =========================================================

def build_comparison_features(blocking_candidate_pairs, blocking_base):
    """
    Calcula variables de comparación sobre los pares candidatos.

    Parámetros
    ----------
    blocking_candidate_pairs : pandas.DataFrame
        DataFrame con:
        - left_person_id
        - right_person_id

    blocking_base : pandas.DataFrame
        DataFrame con:
        - person_id
        - full_name_clean
        - age
        - capture_date

    Regresa
    -------
    pandas.DataFrame
        DataFrame con variables de comparación:
        - left_person_id
        - right_person_id
        - name_trigram_score
        - name_levenshtein_score
        - birth_date_difference
    """
    left_base = blocking_base.rename(columns={
        "person_id": "left_person_id",
        "full_name_clean": "left_full_name_clean",
        "age": "left_age",
        "capture_date": "left_capture_date",
    })

    right_base = blocking_base.rename(columns={
        "person_id": "right_person_id",
        "full_name_clean": "right_full_name_clean",
        "age": "right_age",
        "capture_date": "right_capture_date",
    })

    comparison_features = (
        blocking_candidate_pairs
        .merge(left_base, on="left_person_id", how="left")
        .merge(right_base, on="right_person_id", how="left")
        .copy()
    )

    comparison_features["name_trigram_score"] = comparison_features.apply(
        lambda row: compare_names_trigram(
            row["left_full_name_clean"],
            row["right_full_name_clean"]
        ),
        axis=1
    )

    comparison_features["name_levenshtein_score"] = comparison_features.apply(
        lambda row: compare_names_levenshtein(
            row["left_full_name_clean"],
            row["right_full_name_clean"]
        ),
        axis=1
    )

    comparison_features["birth_date_difference"] = comparison_features.apply(
        lambda row: compare_birth_date(
            estimate_birth_date(row["left_age"], row["left_capture_date"]),
            estimate_birth_date(row["right_age"], row["right_capture_date"])
        ),
        axis=1
    )

    comparison_features = comparison_features[
        [
            "left_person_id",
            "right_person_id",
            "name_trigram_score",
            "name_levenshtein_score",
            "birth_date_difference",
        ]
    ].reset_index(drop=True)

    return comparison_features


def run_comparison_features(blocking_candidate_pairs, blocking_base):
    """
    Wrapper que ejecuta las comparaciones.
    """
    return build_comparison_features(blocking_candidate_pairs, blocking_base)


