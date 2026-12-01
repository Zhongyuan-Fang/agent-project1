import json
import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def gmv_retro(records):
    if len(records) == 0:
        return "暂无数据，无法复盘"
    prompt = f"""
    根据这批带货生成记录，从选品、query方向、文案风格三个维度输出简短优化建议。
    记录：{json.dumps(records, ensure_ascii=False)}
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0.5)
        return res_text
    except Exception as e:
        st.error(f"复盘诊断异常：{e}")
        return "复盘失败"
