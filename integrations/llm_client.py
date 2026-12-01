import streamlit as st
from openai import OpenAI

def get_secret(key_name: str, default: str = "") -> str:
    try:
        return st.secrets.get(key_name, default)
    except Exception:
        return default

class LLMClient:
    def __init__(self):
        self.api_key = get_secret("DEEPSEEK_API_KEY")
        self.base_url = get_secret("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        self.model_name = "deepseek-chat"

    def chat_completion(self, prompt: str):
        resp = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}]
        )
        return resp.choices[0].message.content
