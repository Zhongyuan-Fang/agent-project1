import sqlite3
import pandas as pd

def get_hot_queries():
    conn = sqlite3.connect("hot_query.db")
    df = pd.read_sql("""
        SELECT DISTINCT query, normalized_score AS hot_score
        FROM hot_queries
        ORDER BY normalized_score DESC
    """, conn)
    conn.close()
    return df.to_dict("records")
