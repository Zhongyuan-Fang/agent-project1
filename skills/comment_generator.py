import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def gen_comment_closer(sku_info, article_text):
    prompt = f"""
    根据商品信息和种草文案，写2-3条自然的评论区答疑引导话术，不要硬广导流。
    商品：{sku_info}
    文案：{article_text}
    直接返回话术列表
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0.7)
        return res_text
    except Exception as e:
        st.error(f"评论话术生成异常：{e}")
        return None
