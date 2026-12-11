"""
Script para preparar entidades.csv para el pipeline de record linkage.
Convierte las columnas del nuevo formato al formato esperado por el pipeline.
"""

import pandas as pd
from datetime import datetime


def prepare_entidades_data(csv_path: str = "../data/entidades.csv") -> pd.DataFrame:
    """
    Carga entidades.csv y lo prepara para el pipeline.

    Mapeo de columnas:
    - id -> usada como referencia
    - nombre -> name
    - primer_apellido -> first_surname
    - segundo_apellido -> second_surname
    - fecha_nacimiento -> age (calculada)
    - lugar_nacimiento -> descartada (no usada en el pipeline)

    Parámetros
    ----------
    csv_path : str
        Ruta al archivo entidades.csv

    Regresa
    -------
    pd.DataFrame
        DataFrame preparado con columnas:
        - name
        - first_surname
        - second_surname
        - age
        - capture_date (fecha de hoy)
        - original_id (id del archivo original)
    """

    # Leer archivo
    df = pd.read_csv(csv_path)

    # Crear copia
    df_prep = df.copy()

    # Guardar el id original
    df_prep["original_id"] = df_prep["id"]

    # Mapear columnas
    df_prep = df_prep.rename(columns={
        "nombre": "name",
        "primer_apellido": "first_surname",
        "segundo_apellido": "second_surname",
    })

    # Calcular edad a partir de fecha_nacimiento (formato DD/MM/YYYY)
    def calcular_edad(fecha_str):
        if pd.isna(fecha_str) or fecha_str == "":
            return None

        try:
            fecha = pd.to_datetime(fecha_str, format="%d/%m/%Y")
            hoy = datetime.now()
            edad = hoy.year - fecha.year
            # Ajustar si el cumpleaños aún no ha llegado este año
            if (hoy.month, hoy.day) < (fecha.month, fecha.day):
                edad -= 1
            return edad
        except:
            return None

    df_prep["age"] = df_prep["fecha_nacimiento"].apply(calcular_edad)

    # Agregar capture_date como hoy
    df_prep["capture_date"] = datetime.now().strftime("%Y-%m-%d")

    # Seleccionar columnas necesarias
    df_prep = df_prep[[
        "name",
        "first_surname",
        "second_surname",
        "age",
        "capture_date",
        "original_id"
    ]]

    return df_prep


if __name__ == "__main__":
    df_prep = prepare_entidades_data()
    print("DataFrame preparado:")
    print(df_prep.head(10))
    print(f"\nTotal de registros: {len(df_prep)}")
    print(f"Columnas: {list(df_prep.columns)}")
    print(f"\nInfo:")
    print(df_prep.info())
