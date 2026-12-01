import json
import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

sku_pool = [
    {"id": "sku001", "name": "UPF50 大檐防晒帽", "卖点": "防紫外线、可折叠、透气"},
    {"id": "sku002", "name": "350ml 便携随行水杯", "卖点": "防漏、轻便、耐高温"},
    {"id": "sku003", "name": "迷你桌面除湿机", "卖点": "静音、体积小、宿舍可用"},
    {"id": "sku004", "name": "简约通勤帆布包", "卖点": "自重轻、多隔层、耐磨"},
    {"id": "sku005", "name": "凉感冰丝运动短袖", "卖点": "速干透气、弹力好"},
]

def match_sku(query):
    prompt = f"""
    根据搜索词：{query}，从下面商品列表里选出最合适的一个商品，只返回商品的json，不要额外文字。
    商品列表：{sku_pool}
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0)
        return json.loads(res_text)
    except Exception as e:
        st.error(f"SKU匹配异常:{e}")
        return None
