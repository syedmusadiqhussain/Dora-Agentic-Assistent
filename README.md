# 🤖 Dora - Agentic AI Vision Assistant

Dora is a real-time AI assistant with live webcam vision, voice input, 
and voice output. Ask Dora anything about what it sees through your camera 
— by typing or speaking — and it responds with both text and natural voice.

---

## ✨ Features

- 📷 **Live Webcam Vision** — Capture frames and send them to AI for analysis
- 🎤 **Voice Input** — Speak your question using your microphone (Whisper STT)
- 💬 **Text Chat** — Type questions and get instant AI responses
- 🔊 **Voice Output** — Dora speaks her answers using ElevenLabs TTS
- 🧠 **Conversation Memory** — Full chat history maintained across turns
- ⚡ **OpenRouter Backend** — Uses Claude claude-opus-4-5 via OpenRouter API

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | Gradio 4.44.1 |
| LLM + Vision | Claude claude-opus-4-5 via OpenRouter |
| Speech to Text | OpenAI Whisper (local, base model) |
| Text to Speech | ElevenLabs eleven_multilingual_v2 |
| Language | Python 3.10+ |

---

## 📁 Project Structure

```
dora-agentic-assistant/
├── main.py              # Gradio UI and app entry point
├── agent.py             # OpenRouter + Claude vision logic
├── tts.py               # ElevenLabs text-to-speech
├── stt.py               # Whisper speech-to-text
├── requirements.txt     # Python dependencies
├── .env                 # API keys (not committed to git)
├── .gitignore           # Excludes .env and cache files
└── README.md            # This file
```

🚀 Quick Start
1. Clone the repository
```bash
git clone https://github.com/syedmusadiqhussain/Dora-Agentic-Assistent.git
cd Dora-Agentic-Assistent
```
2. Create virtual environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```
3. Install dependencies
```bash
pip install -r requirements.txt
```
4. Create .env file
Create a .env file in the project root:
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=anthropic/claude-opus-4-5
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=ZF6FPAbjXT4488VcRRnw
```
5. Run the app
```bash
python main.py
```
6. Open browser
http://127.0.0.1:7862

🔑 API Keys Required
Service | Where to get it | Used for
--- | --- | ---
OpenRouter | https://openrouter.ai | Claude vision + chat
ElevenLabs | https://elevenlabs.io | Voice responses

💡 How to Use

Allow camera access when browser asks
Click "📸 Capture Frame" to take a snapshot from webcam
Type a question in the text box and click Send

Example: "What do you see?"
Example: "What am I holding?"
Example: "How many fingers am I showing?"


OR record your voice using the microphone input
Dora will respond in text (chat) and speak the answer automatically

⚙️ Requirements
openai
elevenlabs
gradio==4.44.1
openai-whisper
python-dotenv
Pillow
numpy

🧑‍💻 Author
Syed Musadiq Hussain
GitHub: @syedmusadiqhussain

📄 License
MIT License — free to use, modify, and distribute.
