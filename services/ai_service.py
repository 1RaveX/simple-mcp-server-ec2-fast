import json
from typing import Any, Dict

import httpx

from config import (
    AI_API_KEY,
    AI_DEFAULT_MODEL,
    AI_ENDPOINT,
    AI_PROVIDER,
    AI_REQUEST_TIMEOUT_SECONDS,
)


class AIService:
    def __init__(
        self,
        provider: str = AI_PROVIDER,
        api_key: str = AI_API_KEY,
        endpoint: str = AI_ENDPOINT,
        default_model: str = AI_DEFAULT_MODEL,
        timeout_seconds: float = AI_REQUEST_TIMEOUT_SECONDS,
    ):
        self.provider = provider.lower().strip()
        self.api_key = api_key.strip()
        self.endpoint = endpoint.strip()
        self.default_model = default_model.strip()
        self.timeout_seconds = timeout_seconds

    def is_configured(self) -> bool:
        return bool(self.provider and self.api_key)

    def summarize_operation(self, action: str, payload: Dict[str, Any], result: Any) -> str:
        prompt = self._build_prompt(action, payload, result)
        if not self.is_configured():
            return self._local_summary(action, payload, result)

        if self.provider == "openai":
            return self._call_openai(prompt)

        return self._call_generic(prompt)

    def _build_prompt(self, action: str, payload: Dict[str, Any], result: Any) -> str:
        return (
            f"Eres un asistente de operaciones en AWS EC2. "
            f"He ejecutado la acción '{action}' con los parámetros {json.dumps(payload, ensure_ascii=False)}. "
            f"El resultado obtenido es {json.dumps(result, default=str, ensure_ascii=False)}. "
            "Resume en español el resultado y los siguientes pasos recomendados."
        )

    def _call_openai(self, prompt: str) -> str:
        url = self.endpoint or "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.default_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": 250,
        }
        return self._post_request(url, headers, payload)

    def _call_generic(self, prompt: str) -> str:
        url = self.endpoint
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {"prompt": prompt}
        return self._post_request(url, headers, payload)

    def _post_request(self, url: str, headers: Dict[str, str], payload: Dict[str, Any]) -> str:
        try:
            response = httpx.post(url, json=payload, headers=headers, timeout=self.timeout_seconds)
            response.raise_for_status()
            data = response.json()
            if self.provider == "openai":
                return self._extract_openai_content(data)
            return self._extract_generic_content(data)
        except (httpx.HTTPError, ValueError) as error:
            return f"No se pudo generar el resumen de IA: {error}"

    def _extract_openai_content(self, data: Dict[str, Any]) -> str:
        choices = data.get("choices") or []
        if not choices:
            raise ValueError("Respuesta de OpenAI sin elecciones.")
        message = choices[0].get("message") or {}
        return message.get("content", "Sin contenido de IA.").strip()

    def _extract_generic_content(self, data: Dict[str, Any]) -> str:
        if "content" in data:
            return str(data["content"]).strip()
        if "text" in data:
            return str(data["text"]).strip()
        return json.dumps(data, ensure_ascii=False)

    def _local_summary(self, action: str, payload: Dict[str, Any], result: Any) -> str:
        return (
            f"Acción '{action}' completada. "
            f"Parámetros: {json.dumps(payload, ensure_ascii=False)}. "
            f"Resultado: {json.dumps(result, default=str, ensure_ascii=False)}. "
            "Para usar IA real, configure AI_PROVIDER, AI_API_KEY y opcionalmente AI_ENDPOINT."
        )
