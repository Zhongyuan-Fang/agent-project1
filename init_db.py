import sqlite3
DB_PATH = "hot_query.db"
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# 热点表
cur.execute('''
CREATE TABLE IF NOT EXISTS hot_query (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT,
    hot_score REAL,
    intent_score REAL
)
''')
# 缓存表
cur.execute('''
CREATE TABLE IF NOT EXISTS generated_cache (
    query TEXT,
    style TEXT,
    content TEXT,
    PRIMARY KEY (query, style)
)
''')
conn.commit()
conn.close()
print("✅ 两张数据表创建成功")
