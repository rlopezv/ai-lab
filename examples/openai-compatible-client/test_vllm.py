from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="local-dev")

response = client.chat.completions.create(
    model="Qwen/Qwen2.5-1.5B-Instruct",
    messages=[{"role": "user", "content": "Explica RAG en una frase."}],
)

print(response.choices[0].message.content)
