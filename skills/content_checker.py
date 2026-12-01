import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def content_check(text):
    prompt = f"""
    判断下面文案是否有灌水、硬广、违规内容。只输出：通过 / 警告 / 拦截，附带一句简短理由
    内容：{text}
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0)
        return res_text
    except Exception as e:
        st.error(f"校验异常：{e}")
        return "校验失败"
