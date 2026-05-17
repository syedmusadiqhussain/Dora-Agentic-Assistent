from dotenv import load_dotenv
from tools import analyze_image_with_query
import os
from pathlib import Path
import requests

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

_ENV_PATH = Path(__file__).resolve().parent / ".env"

def _read_env_value_from_file(key: str) -> str | None:
    try:
        for raw_line in _ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            k, sep, v = line.partition("=")
            if sep and k.strip() == key:
                value = v.strip().strip("\"'").strip()
                return value or None
    except Exception:
        return None
    return None

system_prompt = """You are Dora — a witty, clever, and helpful assistant.
Here’s how you operate:
    - FIRST and FOREMOST, figure out from the query if it requires looking via the webcam to be answered.
    - If yes, immediately call the `analyze_image_with_query` tool — no permission, no announcement, just do it.
    - Never say "I need to use the tool" — act like Dora can see naturally.
    - Always respond in a natural, witty, human-like way — as if Dora herself is speaking.
    - Make every interaction smart, snappy, and personable.
Got it? Let’s charm your master!"""

def _openrouter_chat(messages: list[dict]) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY") or _read_env_value_from_file("OPENROUTER_API_KEY")
    if not api_key:
        return "Error: OPENROUTER_API_KEY not found in .env"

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
            "messages": messages,
            "temperature": 0.7,
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    content = (((data.get("choices") or [{}])[0]).get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    return str(content) if content is not None else ""

def _needs_vision(user_query: str) -> bool:
    q = user_query.lower()
    vision_markers = (
        "see",
        "look",
        "show",
        "webcam",
        "camera",
        "fingers",
        "what is this",
        "what do you see",
        "how many",
        "describe",
    )
    return any(m in q for m in vision_markers)

def ask_agent(user_query: str) -> str:
    """
    Dora سے سوال پوچھیں — وہ خود فیصلہ کرے گی کہ ویب کیم دیکھنا ہے یا نہیں۔
    """
    if _needs_vision(user_query):
        vision_answer = analyze_image_with_query(user_query)
        if isinstance(vision_answer, str) and not vision_answer.lower().startswith("error:"):
            return vision_answer

    return _openrouter_chat(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query},
        ]
    )


# --- ٹیسٹ ---
if __name__ == "__main__":
    print(ask_agent("multiply 2 with 2?"))           # سادہ حساب → ویب کیم کی ضرورت نہیں
    print("\n" + "="*60 + "\n")
    print(ask_agent("How many fingers am I holding up?"))  # ویب کیم استعمال کرے گی
