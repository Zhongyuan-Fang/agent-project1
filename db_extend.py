import sqlite3

DB_PATH = "hot_query.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# 给原有表新增intent_score字段，用来存打分，不改动原有数据
cur.execute("""
ALTER TABLE hot_query ADD COLUMN intent_score REAL DEFAULT 0.0;
""")

# 新建缓存表：query + 风格 作为唯一键，避免重复调用大模型
cur.execute("""
CREATE TABLE IF NOT EXISTS generated_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    style TEXT NOT NULL,
    content TEXT NOT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(query, style)
);
""")

conn.commit()
conn.close()
print("数据表扩展完成，原始真实数据保留不变")
