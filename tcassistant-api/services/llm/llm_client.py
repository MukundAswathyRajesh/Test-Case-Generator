import requests
from typing import Dict,Any
class LLMClient:
    def __init__(self, model: str = "qwen3.5:4b", base_url: str = "http://127.0.0.1:11434"):
        self.model = model
        self.base_url = base_url

    def generate(self, prompt: str) -> Dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            },
            timeout=3600
        )
        response.raise_for_status()

        data = response.json()
        return {
            "text": data.get("response", "")
        }
        