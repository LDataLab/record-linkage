from src.pipelines.grafo_dfs import grafo_dfs
from src.utils.general import get_db_conn_sql_alchemy
from sqlalchemy import create_engine 
import pandas as pd


conn_db = create_engine("postgresql+psycopg2://")

# 0.8 score
# 10 top scores

q = """
    select * from record_linkage.scores_cercanos
    """
    df_matches = pd.read_sql(q, conn_db)
    print(df_matches.shape)
    dfs_matches_resultados = grafo_dfs(df_matches)


    print(dfs_matches_resultados[dfs_matches_resultados.match == 1]['id_involved'].values)


