import sys
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

import json
import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def match_sku(selected_query):
    prompt = f"""
根据搜索词：{selected_query}
从下面商品列表挑选最合适商品返回json：
商品列表：
[
    {{"name":"智能手机","卖点":"高性能、长续航"}},
    {{"name":"无线耳机","卖点":"降噪、轻便"}},
    {{"name":"便携充电宝","卖点":"大容量、快充"}},
    {{"name":"防晒衣","卖点":"透气轻薄、防紫外线"}}
]
只返回纯json，不要额外文字。
"""
    try:
        res_text = llm.chat_completion(prompt, temperature=0)
        sku_info = json.loads(res_text)
        return sku_info
    except Exception as e:
        raw_err = str(e)
        err_msg = raw_err.encode("utf-8", errors="replace").decode("utf-8")
        st.error(f"商品匹配异常：{err_msg}")
