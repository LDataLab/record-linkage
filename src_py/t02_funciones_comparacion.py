import pandas as pd
import re
import unicodedata
from difflib import SequenceMatcher


# =========================================================
# RECORD LINKAGE: FUNCIONES DE COMPARACIÓN
# =========================================================

def clean_text(input_text):
    """
    Limpia texto para record linkage:
    - pasa a minúsculas
    - quita acentos
    - deja solo letras y espacios
    - quita espacios sobrantes
    """
    if pd.isna(input_text):
        return ""

    text = str(input_text).lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-zñü ]", "", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def compare_names_trigram(name_left, name_right):
    """
    Aproximación simple a una similitud entre cadenas.
    Aquí dejamos una versión sencilla para clase.
    """
    left = clean_text(name_left)
    right = clean_text(name_right)

    return SequenceMatcher(None, left, right).ratio()


def levenshtein_distance(text_left, text_right):
    """
    Distancia de Levenshtein clásica.
    """
    left = clean_text(text_left)
    right = clean_text(text_right)

    n = len(left)
    m = len(right)

    if n == 0:
        return m
    if m == 0:
        return n

    dp = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if left[i - 1] == right[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,      # eliminación
                dp[i][j - 1] + 1,      # inserción
                dp[i - 1][j - 1] + cost  # sustitución
            )

    return dp[n][m]


def compare_names_levenshtein(text_left, text_right):
    """
    Similitud de Levenshtein normalizada entre 0 y 1.
    1 significa idénticos.
    """
    left = clean_text(text_left)
    right = clean_text(text_right)

    max_length = max(len(left), len(right))

    if max_length == 0:
        return 1.0

    distance = levenshtein_distance(left, right)
    return 1 - (distance / max_length)


def estimate_birth_date(age_years, capture_date):
    """
    Aproxima fecha de nacimiento a partir de edad y fecha de captura.
    """
    if pd.isna(age_years) or pd.isna(capture_date):
        return pd.NaT

    capture_date = pd.to_datetime(capture_date)
    return capture_date - pd.DateOffset(years=int(age_years))


def compare_birth_date(birth_date_left, birth_date_right):
    """
    Diferencia absoluta en años entre dos fechas.
    Si falta alguna, regresa 100.
    """
    if pd.isna(birth_date_left) or pd.isna(birth_date_right):
        return 100

    birth_date_left = pd.to_datetime(birth_date_left)
    birth_date_right = pd.to_datetime(birth_date_right)

    years_difference = abs(birth_date_left.year - birth_date_right.year)

    if (
        (birth_date_left.month, birth_date_left.day)
        < (birth_date_right.month, birth_date_right.day)
    ):
        # ajuste leve si quieres ser más cuidadosa con años cumplidos
        pass

    return years_difference

