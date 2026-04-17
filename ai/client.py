"""LLM客户端 — OpenAI SDK统一接口"""

from __future__ import annotations

from openai import OpenAI

from config.settings import settings


class CLLMClient:
    """LLM客户端 — 支持 GLM/GPT-4o/Qwen 切换"""

    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.llm_api_key or "dummy",
            base_url=settings.llm_base_url,
        )
        self._model = settings.llm_model
        self._temperature = settings.llm_temperature

    def chat(self, messages: list[dict], **kwargs) -> str:
        """发送聊天请求

        Args:
            messages: [{"role": "system/user/assistant", "content": "..."}]

        Returns:
            模型回复文本
        """
        response = self._client.chat.completions.create(
            model=kwargs.get("model", self._model),
            messages=messages,
            temperature=kwargs.get("temperature", self._temperature),
            max_tokens=kwargs.get("max_tokens", 500),
        )
        return response.choices[0].message.content or ""

    def chat_json(self, messages: list[dict], **kwargs) -> dict:
        """发送请求并解析JSON响应"""
        import json
        content = self.chat(messages, **kwargs)
        try:
            # 尝试提取JSON
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
            return {"raw": content}
        except json.JSONDecodeError:
            return {"raw": content}
