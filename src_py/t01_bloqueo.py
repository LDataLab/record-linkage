import pandas as pd
import unicodedata

# ======================================================== 
# RECORD LINKAGE: BLOQUEO 
# 1. Crear una base limpia para bloqueo 
# 2. Generar pares candidatos dentro de cada bloque 
# =========================================================

def normalize_text(text):
    """
    Convierte a minúsculas, quita acentos y elimina espacios extra.
    Si el valor es nulo, regresa cadena vacía.
    """
    if pd.isna(text):
        return ""

    text = str(text).strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return text


def build_blocking_base(df_involved):
    """
    Crea la tabla base para bloqueo.

    Parámetros
    ----------
    df_involved : pandas.DataFrame
        DataFrame con columnas:
        - name
        - first_surname
        - second_surname
        - age
        - capture_date

    Regresa
    -------
    pandas.DataFrame
        Base limpia con:
        - person_id
        - first_letter_name
        - first_letter_first_surname
        - full_name_clean
        - age
        - capture_date
    """
    df = df_involved.copy()

    df["name_clean"] = df["name"].apply(normalize_text)
    df["first_surname_clean"] = df["first_surname"].apply(normalize_text)
    df["second_surname_clean"] = df["second_surname"].apply(normalize_text)

    df["first_letter_name"] = df["name_clean"].str[:1]
    df["first_letter_first_surname"] = df["first_surname_clean"].str[:1]

    df["full_name_clean"] = (
        df["name_clean"].fillna("") + " "
        + df["first_surname_clean"].fillna("") + " "
        + df["second_surname_clean"].fillna("")
    ).str.strip().str.replace(r"\s+", " ", regex=True)

    blocking_base = df[
        [
            "original_id",
            "first_letter_name",
            "first_letter_first_surname",
            "full_name_clean",
            "age",
            "capture_date",
        ]
    ].copy()

    blocking_base.insert(0, "person_id", range(1, len(blocking_base) + 1))

    return blocking_base


def build_blocking_candidate_pairs(blocking_base, blocking_type="name_only"):
    """
    Genera pares candidatos con distintos esquemas de bloqueo.

    Parámetros
    ----------
    blocking_base : pandas.DataFrame
        Resultado de build_blocking_base().

    blocking_type : str
        Tipo de bloqueo:
        - "name_only": primera letra del nombre
        - "name_and_surname": primera letra del nombre + primera letra del primer apellido

    Regresa
    -------
    pandas.DataFrame
        Pares candidatos.
    """
    left = blocking_base.rename(columns={"person_id": "left_person_id"})
    right = blocking_base.rename(columns={"person_id": "right_person_id"})

    if blocking_type == "name_only":
        merge_keys = ["first_letter_name"]
    elif blocking_type == "name_and_surname":
        merge_keys = ["first_letter_name", "first_letter_first_surname"]
    else:
        raise ValueError(
            "blocking_type debe ser 'name_only' o 'name_and_surname'"
        )

    candidate_pairs = left.merge(
        right,
        on=merge_keys,
        how="inner"
    )

    candidate_pairs = candidate_pairs[
        candidate_pairs["left_person_id"] < candidate_pairs["right_person_id"]
    ].copy()

    columns_to_keep = ["left_person_id", "right_person_id"] + merge_keys

    candidate_pairs = candidate_pairs[
        columns_to_keep
    ].reset_index(drop=True)

    return candidate_pairs


def run_blocking(df_involved, blocking_type="name_only"):
    """
    Wrapper que ejecuta el bloqueo completo.

    Parámetros
    ----------
    df_involved : pandas.DataFrame
        Datos de entrada.

    blocking_type : str
        Tipo de bloqueo a usar:
        - "name_only"
        - "name_and_surname"

    Regresa
    -------
    dict
        Diccionario con:
        - blocking_base
        - blocking_candidate_pairs
    """
    blocking_base = build_blocking_base(df_involved)
    blocking_candidate_pairs = build_blocking_candidate_pairs(
        blocking_base,
        blocking_type=blocking_type
    )

    return {
        "blocking_base": blocking_base,
        "blocking_candidate_pairs": blocking_candidate_pairs,
    }