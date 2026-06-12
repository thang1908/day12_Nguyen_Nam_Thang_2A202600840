from __future__ import annotations

import json
from functools import cached_property

from .config import settings


class ModelConfigError(RuntimeError):
    pass


class ModelCallError(RuntimeError):
    pass


class OpenAIChatbot:
    def __init__(
        self,
        api_key: str,
        model_name: str,
        temperature: float,
        system_prompt: str,
        max_history_messages: int,
    ):
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.system_prompt = system_prompt
        self.max_history_messages = max_history_messages

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    @cached_property
    def client(self):
        if not self.api_key:
            raise ModelConfigError("OPENAI_API_KEY is not configured")

        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            openai_api_key=self.api_key,
            model=self.model_name,
            temperature=self.temperature,
        )

    def build_messages(self, message: str, history: list[str]):
        from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

        messages = [SystemMessage(content=self.system_prompt)]
        for item in history[-self.max_history_messages :]:
            try:
                entry = json.loads(item)
            except json.JSONDecodeError:
                continue

            role = entry.get("role")
            content = entry.get("content")
            if not content:
                continue
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))

        messages.append(HumanMessage(content=message))
        return messages

    def generate(self, message: str, history: list[str]) -> str:
        try:
            response = self.client.invoke(self.build_messages(message, history))
        except Exception as exc:
            raise ModelCallError(str(exc)) from exc

        reply = (getattr(response, "content", "") or "").strip()
        if not reply:
            raise ModelCallError("OpenAI returned an empty answer")
        return reply


chatbot_model = OpenAIChatbot(
    api_key=settings.openai_api_key,
    model_name=settings.openai_model,
    temperature=settings.openai_temperature,
    system_prompt=settings.chatbot_system_prompt,
    max_history_messages=settings.max_history_messages,
)
