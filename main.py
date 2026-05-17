import os
import base64
import gradio as gr
from agent import analyze_frame_and_respond
from voice_input import transcribe_audio
from text_to_speech import speak
import traceback
from PIL import Image
import io
from dotenv import load_dotenv

load_dotenv()

# Debug: print environment variable status
print("=== ENV CHECK ===")
print(f"OPENROUTER_API_KEY: {'SET' if os.getenv('OPENROUTER_API_KEY') else 'MISSING'}")
print(f"ELEVENLABS_API_KEY: {'SET' if os.getenv('ELEVENLABS_API_KEY') else 'MISSING'}")
print(f"ELEVENLABS_VOICE_ID: {os.getenv('ELEVENLABS_VOICE_ID', 'NOT SET')}")
print(f"OPENROUTER_MODEL: {os.getenv('OPENROUTER_MODEL', 'NOT SET')}")
print("=================")

def convert_frame_to_base64(frame):
    """Convert a numpy array frame to a base64 PNG string using PIL (as required)."""
    if frame is None:
        return None
    # Convert numpy array (H,W,3) to PIL Image
    img = Image.fromarray(frame)
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{b64}"

def send_message(text_input, webcam_frame, history):
    """Handle a text query (optionally with an image).

    If ``webcam_frame`` is ``None`` we allow a text‑only request. The function
    returns the updated chat history, an optional audio file path and a cleared
    text input for the UI.
    """
    try:
        # Prepare display message (avoid sending empty strings to the model).
        display_msg = text_input or ""

        if webcam_frame is None:
            frame_b64 = None
        else:
            frame_b64 = convert_frame_to_base64(webcam_frame)

        response = analyze_frame_and_respond(display_msg, frame_b64, history)
        # Attempt to generate speech; if ElevenLabs API key is missing, skip audio.
        try:
            audio_path = speak(response)
        except Exception as e:
            print("=== TTS ERROR (ignored) ===")
            traceback.print_exc()
            audio_path = None
        history = history + [(display_msg, response)]
        return history, audio_path, ""
    except Exception as e:
        print("=== SEND ERROR ===")
        traceback.print_exc()
        return history, None, f"Error: {str(e)}"

def handle_voice(audio_input, webcam_frame, history):
    """Handle voice input from Gradio Audio component.
    Gradio returns a tuple (filepath, sample_rate). We only need the filepath.
    """
    try:
        if audio_input is None or webcam_frame is None:
            return history, None
        audio_filepath = audio_input[0] if isinstance(audio_input, (list, tuple)) else audio_input
        text = transcribe_audio(audio_filepath)
        frame_b64 = convert_frame_to_base64(webcam_frame)
        response = analyze_frame_and_respond(text, frame_b64, history)
        try:
            audio_path = speak(response)
        except Exception as e:
            print("=== TTS ERROR (ignored) ===")
            traceback.print_exc()
            audio_path = None
        history = history + [(f"[Voice]: {text}", response)]
        return history, audio_path
    except Exception as e:
        print("=== VOICE ERROR ===")
        traceback.print_exc()
        return history, None

def clear_chat():
    return [], None, ""

with gr.Blocks() as demo:
    state = gr.State([])  # conversation history
    with gr.Row():
        # Replace streaming webcam with snapshot mode and a capture button.
        with gr.Column(scale=1):
            # Gradio's Image component does not support the 'mirror_webcam' argument in recent versions.
            # Removed the unsupported argument to prevent TypeError during initialization.
            webcam = gr.Image(
                sources=["webcam"],
                type="numpy",
                label="📷 Live Camera - Click Capture before sending",
                streaming=False,
            )
            capture_btn = gr.Button("📸 Capture Frame", variant="secondary")
            captured_frame = gr.Image(
                type="numpy",
                label="Captured Frame (sent to AI)",
                visible=True,
                interactive=False,
            )
            # When the capture button is pressed, store the current webcam frame.
            capture_btn.click(fn=lambda frame: frame, inputs=[webcam], outputs=[captured_frame])
        with gr.Column():
            chatbot = gr.Chatbot(label="Conversation")
            txt = gr.Textbox(placeholder="Type your question...", label="Chat Input")
            voice = gr.Audio(sources=["microphone"], type="filepath", label="Voice Input")
            send_btn = gr.Button("Send")
            clear_btn = gr.Button("Clear Chat")
            audio_out = gr.Audio(label="Dora's Voice Response", autoplay=True)

        # Use captured_frame instead of raw webcam feed.
        send_btn.click(
            fn=send_message,
            inputs=[txt, captured_frame, state],
            outputs=[state, audio_out, txt],
        )
    send_btn.click(fn=lambda s: s, inputs=[state], outputs=[chatbot])
    # Process voice input and update state and audio output
    voice.change(
        fn=handle_voice,
        inputs=[voice, captured_frame, state],
        outputs=[state, audio_out],
    )
    # Update chatbot display after voice processing
    voice.change(fn=lambda s: s, inputs=[state], outputs=[chatbot])
    clear_btn.click(fn=clear_chat, outputs=[state, audio_out, txt])
    clear_btn.click(fn=lambda: [], inputs=None, outputs=[chatbot])

if __name__ == "__main__":
    print("=== Starting Dora AI Assistant ===")
    print(f"OPENROUTER_API_KEY: {'SET' if os.environ.get('OPENROUTER_API_KEY') else 'MISSING'}")
    print(f"ELEVENLABS_API_KEY: {'SET' if os.environ.get('ELEVENLABS_API_KEY') else 'MISSING'}")
    # Use an alternative port to avoid conflicts. 7865 is typically free.
    # Use a different free port to avoid conflicts (7870).
    demo.launch(
        server_name="127.0.0.1",
        server_port=7870,
        share=False,
        show_error=True,
        inbrowser=True,
    )
