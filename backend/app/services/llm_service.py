from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import get_settings


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def complete_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
        raw = await self.complete(system_prompt, user_prompt, temperature=0.1)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start = raw.find("{")
            end = raw.rfind("}")
            if start >= 0 and end > start:
                return json.loads(raw[start : end + 1])
        return None

    async def complete(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str | None:
        if self.settings.groq_api_key:
            return await self._groq(system_prompt, user_prompt, temperature)
        return None

    async def _groq(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.settings.groq_api_key}"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                },
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
