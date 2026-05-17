import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

print("ElevenLabs Key:", ELEVENLABS_API_KEY[:6] + "..." if ELEVENLABS_API_KEY else "Not found")
print("OpenRouter Key:", OPENROUTER_API_KEY[:6] + "..." if OPENROUTER_API_KEY else "Not found")
