import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def generate_copy(query, sku_info, style_prompt):
    prompt = f"""
{style_prompt}
根据搜索词：{query}，商品信息：{sku_info}
写适合搜索种草的标题+文案，简短自然。
严格输出格式：标题：xxx 文案：xxx
"""
    try:
        res_text = llm.chat_completion(prompt, temperature=0.7)
        if res_text and res_text.strip() != "":
            return res_text.strip()
        else:
            raise Exception("模型返回内容为空")
    except Exception as e:
        raw_err = str(e)
        err_msg = raw_err.encode("utf-8", errors="replace").decode("utf-8")
        st.error(f"文案生成异常：{err_msg}")
