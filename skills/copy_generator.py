import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def generate_copy(query, sku_info):
    prompt = f"""
    根据搜索词：{query}，商品信息：{sku_info}
    写适合搜索种草的标题+文案，简短自然。输出格式：标题：xxx 文案：xxx
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0.7)
        return res_text
    except Exception as e:
        st.error(f"文案生成异常：{e}")
        return None
