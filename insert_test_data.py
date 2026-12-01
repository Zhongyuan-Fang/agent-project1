import sqlite3

conn = sqlite3.connect("hot_query.db")
cur = conn.cursor()

# 先建hot_query表（防止不存在）
cur.execute('''
CREATE TABLE IF NOT EXISTS hot_query (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT,
    hot_score REAL,
    intent_score REAL
)
''')

# 清空旧数据（可选，干净一点）
cur.execute("DELETE FROM hot_query")

test_data = [
    ("便携补光灯", 89.2, 8.1),
    ("保湿面膜", 94.5, 8.7),
    ("无线充电宝", 78.1, 7.4),
    ("香薰蜡烛", 66.3, 6.2),
    ("防晒冰袖", 82.6, 7.9)
]
cur.executemany("INSERT INTO hot_query (query, hot_score, intent_score) VALUES (?,?,?)", test_data)
conn.commit()
conn.close()
print("✅ 5条演示测试数据插入成功！")
