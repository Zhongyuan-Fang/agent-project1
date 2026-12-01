import sys
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def gen_comment_closer(sku_info, article):
    prompt = f"""
根据商品：{sku_info}，种草文案：{article}
生成3条小红书评论区互动提问话术，自然真实，不要广告感。
"""
    try:
        res = llm.chat_completion(prompt, temperature=0.7)
        if res and res.strip() != "":
            return res.strip()
        else:
            raise Exception("返回空")
    except Exception as e:
        raw_err = str(e)
        err_msg = raw_err.encode("utf-8", errors="replace").decode("utf-8")
        st.error(f"导购话术生成异常：{err_msg}")

        return """
1. 上手感觉怎么样？会不会踩雷？
2. 想问下大家日常使用体验如何？
3. 有没有已经入手的朋友说说感受？
"""
