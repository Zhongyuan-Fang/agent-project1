import sys
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")

import os
from openai import OpenAI

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            api_key="你的key",
            base_url="你的接口地址"
        )
        self.model = "deepseek-chat"

    def chat_completion(self, prompt, temperature=0.7):
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role":"user","content":prompt}],
            temperature=temperature
        )
        return resp.choices[0].message.content
