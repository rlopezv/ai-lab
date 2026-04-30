import httpx

resp = httpx.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "llama3.2:3b",
        "messages": [{"role": "user", "content": "Responde en una frase: ¿qué es un laboratorio local de IA?"}],
        "stream": False,
    },
    timeout=120,
)
resp.raise_for_status()
print(resp.json()["message"]["content"])
