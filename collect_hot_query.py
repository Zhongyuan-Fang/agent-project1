import sqlite3
import time
import json
from typing import List, Dict

# ===================== 配置区 =====================
DB_PATH = "hot_query.db"
SCORE_MIN = 0
SCORE_MAX = 100
BLACK_KEYWORDS = ["直播回放", "公告", "热搜榜", "娱乐八卦", "晚会"]
# ==================================================

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS hot_queries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query TEXT NOT NULL,
        raw_score REAL,
        source TEXT NOT NULL,
        normalized_score REAL,
        collect_time TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()


def filter_words(word_list: List[Dict]) -> List[Dict]:
    out = []
    for item in word_list:
        q = item["query"].strip()
        if len(q) < 2:
            continue
        if any(b in q for b in BLACK_KEYWORDS):
            continue
        out.append(item)
    return out


def normalize_score(word_list: List[Dict]) -> List[Dict]:
    if not word_list:
        return []
    scores = [i["raw_score"] for i in word_list]
    min_s, max_s = min(scores), max(scores)
    if max_s == min_s:
        for row in word_list:
            row["normalized_score"] = 50
        return word_list

    for row in word_list:
        norm = (row["raw_score"] - min_s) / (max_s - min_s)
        row["normalized_score"] = norm * (SCORE_MAX - SCORE_MIN) + SCORE_MIN
    return word_list


def save_to_db(word_list: List[Dict]):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    for row in word_list:
        cur.execute("""
            INSERT INTO hot_queries (query, raw_score, source, normalized_score, collect_time)
            VALUES (?, ?, ?, ?, ?)
        """, (
            row["query"],
            row["raw_score"],
            row["source"],
            row["normalized_score"],
            now
        ))
    conn.commit()
    conn.close()


def fetch_douyin_hot() -> List[Dict]:
    mock = [
        {"query": "冰丝防晒帽", "raw_score": 8620},
        {"query": "便携水杯", "raw_score": 7310},
        {"query": "冰丝凉感长裤", "raw_score": 6600},
        {"query": "折叠太阳伞", "raw_score": 5900},
        {"query": "防晒面罩全脸", "raw_score": 5400},
        {"query": "大容量通勤帆布包", "raw_score": 4800},
        {"query": "凉感冰丝短袖", "raw_score": 4300},
        {"query": "小型桌面除湿机", "raw_score": 3900},
    ]
    for x in mock:
        x["source"] = "douyin_open"
    return mock


def fetch_5118_keyword() -> List[Dict]:
    mock = [
        {"query": "遮阳帽夏季", "raw_score": 4200},
        {"query": "学生水杯便携", "raw_score": 3600},
        {"query": "户外防晒面罩", "raw_score": 3100},
        {"query": "通勤大容量帆布袋", "raw_score": 2700},
        {"query": "防紫外线太阳帽", "raw_score": 2400},
        {"query": "宿舍小型除湿器", "raw_score": 2100},
        {"query": "轻薄冰丝上衣", "raw_score": 1800},
        {"query": "防水便携雨伞", "raw_score": 1400},
    ]
    for x in mock:
        x["source"] = "5118_api"
    return mock


def main():
    init_db()
    all_data = []
    try:
        all_data.extend(fetch_douyin_hot())
        all_data.extend(fetch_5118_keyword())
    except Exception as e:
        print("接口拉取异常：", e)
        return

    all_data = filter_words(all_data)
    all_data = normalize_score(all_data)
    save_to_db(all_data)
    print(f"采集完成，共入库 {len(all_data)} 条")
    for i in all_data:
        print(json.dumps(i, ensure_ascii=False))


if __name__ == "__main__":
    main()
