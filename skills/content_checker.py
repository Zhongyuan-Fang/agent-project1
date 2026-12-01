import sys
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

import streamlit as st
from integrations.llm_client import LLMClient
llm = LLMClient()

def content_check(text):
    if not text or text.strip() == "":
        return "拦截，内容为空，无法判断有效性"
    prompt = """
判断下面这条种草文案是否合规，只返回一句话结果：通过 / 警告 / 拦截
文案：{}
""".format(text)
    try:
        res = llm.chat_completion(prompt, temperature=0)
        return res.strip()
    except Exception as e:
        raw_err = str(e)
        err_msg = raw_err.encode("utf-8", errors="replace").decode("utf-8")
        st.error(f"风控校验异常：{err_msg}")

