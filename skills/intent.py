import json
import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def filter_ecommerce_query(raw_query: str):
    prompt = f"""
    判断搜索query是否带有电商购买、选购、比价、避坑、推荐的消费意向。
    只输出JSON：{{"is_ecom": true/false, "reason": "简短理由"}}
    query：{raw_query}
    """
    try:
        res_text = llm.chat_completion(prompt, temperature=0)
        return json.loads(res_text)
    except Exception as e:
        st.error(f"意图识别异常：{e}")
        return {"is_ecom": False, "reason": "识别失败"}
