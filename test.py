from dotenv import load_dotenv
import os
import requests

load_dotenv()

def ask_openrouter(question: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY .env فائل میں نہیں ملی!")

    model = os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:7860",
            "X-Title": "Dora AI Assistant",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": question}],
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    content = (((data.get("choices") or [{}])[0]).get("message") or {}).get("content")
    return content if isinstance(content, str) else str(content)

# === سوال پوچھیں ===
if __name__ == "__main__":
    query = "پاکستان کا دارالحکومت کیا ہے؟"
    print(f"سوال: {query}")
    print("\nجواب:")
    print(ask_openrouter(query))
