# collect_hot_query.py
import requests
import sqlite3
import os
import re
from dotenv import load_dotenv

load_dotenv()
DB_PATH = "hot_query.db"
DATAOKE_APPKEY = os.getenv("DATAOKE_APPKEY")
API_URL = "https://api.dataoke.com/api/goods/hot"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS hot_query (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query TEXT UNIQUE,
        hot_score INTEGER,
        source TEXT,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

def clean_title(raw_title: str):
    text = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9 ]", "", raw_title)
    return text.strip()

def fetch_hot_products():
    if not DATAOKE_APPKEY:
        print("[提示] 未配置DATAOKE_APPKEY，跳过线上采集")
        return []
    params = {
        "appKey": DATAOKE_APPKEY,
        "rankType": 1,
        "pageSize": 30
    }
    try:
        resp = requests.get(API_URL, params=params, timeout=10)
        resp.raise_for_status()
        res_json = resp.json()
        if res_json.get("code") != 0:
            print("接口返回异常：", res_json)
            return []
        return res_json["data"]["list"]
    except Exception as e:
        print("采集请求失败：", e)
        return []

def write_to_db(product_list):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    for item in product_list:
        q = clean_title(item["title"])
        hot = int(item.get("monthSales", 0))
        if q:
            cur.execute("INSERT OR IGNORE INTO hot_query(query, hot_score, source) VALUES (?, ?, ?)",
                        (q, hot, "大淘客热销榜"))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    goods = fetch_hot_products()
    write_to_db(goods)
    print(f"本次采集完成，获取{len(goods)}条热品")
