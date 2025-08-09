import httpx
import json
from backend.core.config import settings


class OllamaClient:
    def __init__(self):
        self.host = settings.OLLAMA_HOST
        self.model = settings.OLLAMA_MODEL
        self.api_url = f"{self.host}/api/generate"

    async def generate(self, prompt: str):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json()["response"]

    async def stream(self, prompt: str):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", self.api_url, json=payload) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes():
                    if chunk:
                        # Ollama streams JSON objects, so we need to decode them
                        try:
                            data = json.loads(chunk)
                            yield data["response"]
                        except json.JSONDecodeError:
                            # Sometimes multiple JSON objects are sent together
                            for line in chunk.decode("utf-8").splitlines():
                                if line:
                                    try:
                                        data = json.loads(line)
                                        yield data["response"]
                                    except json.JSONDecodeError:
                                        print(f"Failed to decode JSON line: {line}")
                                        continue


ollama_client = OllamaClient()
