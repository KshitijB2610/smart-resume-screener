from typing import Optional

import requests

from . import config


def call_llm(prompt: str, max_tokens: int = 500) -> Optional[str]:
    try:
        response = requests.post(
            f"{config.OLLAMA_HOST}/api/generate",
            json={
                "model": config.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": max_tokens},
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json().get("response")
    except requests.exceptions.ConnectionError:
        print(f"[LLM ERROR] Could not reach Ollama at {config.OLLAMA_HOST}")
        return None
    except Exception as exc:
        print(f"[LLM ERROR] {exc}")
        return None
