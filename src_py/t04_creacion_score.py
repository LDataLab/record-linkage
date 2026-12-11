
import pandas as pd


def build_match_scores(comparison_features):
    """
    Calcula un score final de similitud para cada par candidato.

    Parámetros
    ----------
    comparison_features : pandas.DataFrame
        DataFrame con:
        - left_person_id
        - right_person_id
        - name_trigram_score
        - name_levenshtein_score
        - birth_date_difference

    Regresa
    -------
    pandas.DataFrame
        DataFrame con:
        - left_person_id
        - right_person_id
        - match_score
    """
    scores = comparison_features.copy()

    scores["match_score"] = (
        0.50 * scores["name_trigram_score"].fillna(0)
        + 0.50 * scores["name_levenshtein_score"].fillna(0)
        + scores["birth_date_difference"].apply(
            lambda x: 0.10 if pd.notna(x) and x == 0
            else 0.05 if pd.notna(x) and x <= 1
            else 0
        )
    ).round(4)

    scores = scores[
        ["left_person_id", "right_person_id", "match_score"]
    ].copy()

    return scores


def run_match_scores(comparison_features):
    """
    Wrapper que ejecuta el scoring.
    """
    return build_match_scores(comparison_features)
