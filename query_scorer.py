import sqlite3
import re

DB_PATH = "hot_query.db"

# 关键词库
POSITIVE_WORDS = {"修护","平价","降噪","推荐","好用","显瘦","保湿","便携","百搭","懒人","实惠"}
NEGATIVE_WORDS = {"教程","攻略","原理","怎么选","方法","对比测评","科普"}

def calc_score(title: str, sales: int) -> float:
    base = min(sales / 10000, 10)  # 销量封顶10分
    add = 0
    sub = 0
    for w in POSITIVE_WORDS:
        if w in title:
            add += 0.8
    for w in NEGATIVE_WORDS:
        if w in title:
            sub += 0.8
    score = round(base + add - sub, 2)
    return max(0, score)

def score_all_query():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, query, hot_score FROM hot_query")
    rows = cur.fetchall()
    for r in rows:
        qid, q, sales = r
        s = calc_score(q, sales)
        cur.execute("UPDATE hot_query SET intent_score=? WHERE id=?", (s, qid))
    conn.commit()
    conn.close()
    print(f"✅ 共 {len(rows)} 条query完成打分，原始数据未删除")

if __name__ == "__main__":
    score_all_query()
