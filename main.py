# -----------------------------------------------------------------------------
# AI Vision Assistant
#
# Description: This is the main entry point and user interface for the
#              application, a multi-modal AI assistant. It uses Gradio
#              to create a professional web interface that integrates
#              real-time vision, speech-to-text, conversational AI, and
#              text-to-speech capabilities with a streaming-first architecture.
# -----------------------------------------------------------------------------

import gradio as gr
import base64
import cv2
import time

# --- Project Modules ---
from speech_to_text import transcribe_with_groq
from agent import ask_agent_stream, llm as router_llm
from tools import analyze_image_stream
from text_to_speech import text_to_speech_with_elevenlabs


# --- Helper Functions ---


def get_unique_audio_filepath():
    """
    Generates a unique filepath for the audio response using a Unix timestamp.
    This prevents browser caching.
    """
    return f"responses/response_{int(time.time())}.mp3"


# --- State Management ---


def clear_chat():
    """
    Resets the application state by clearing the chatbot history,
    the audio player, and the text input field.
    """
    return [], None, ""


# --- Core AI Logic ---


def vision_router(query: str) -> str:
    """
    Acts as a decision-making layer for vision vs. text mode.
    """
    prompt = f"""
        You are a routing agent. Your task is to determine if a user's query requires looking at an image.
        Respond with a single word: 'vision' if visual context is necessary, or 'text' if not.
        User Query: "{query}"
        Decision:
    """
    try:
        response = router_llm.invoke(prompt)
        decision = response.content.strip().lower()
        return "vision" if "vision" in decision else "text"
    except Exception as e:
        print(f"Error in vision router: {e}")
        return "text"


# --- Gradio Event Handlers ---


def handle_audio_request(audio_input, chat_history, webcam_frame):
    """
    Processes microphone requests with in-chat status updates.
    """
    if not audio_input:
        return
    chat_history.append({"role": "assistant", "content": "Transcribing audio..."})
    yield chat_history, None, ""
    user_text = transcribe_with_groq(audio_input)
    chat_history.pop()
    if not user_text:
        chat_history.append(
            {
                "role": "assistant",
                "content": "Sorry, I couldn't hear that. Please try again.",
            }
        )
        yield chat_history, None, ""
        return
    chat_history.append({"role": "user", "content": user_text})
    yield from handle_text_request(
        user_text, chat_history, webcam_frame, from_audio=True
    )


def handle_text_request(text_input, chat_history, webcam_frame, from_audio=False):
    """
    Processes text requests with a full streaming pipeline and in-chat status updates.
    """
    if not text_input:
        return
    if not from_audio:
        chat_history.append({"role": "user", "content": text_input})
    chat_history.append({"role": "assistant", "content": ""})
    yield chat_history, None, ""
    mode = vision_router(text_input)
    stream = None
    if mode == "vision" and webcam_frame is not None:
        chat_history[-1]["content"] = "Analyzing image..."
        yield chat_history, None, ""
        _, buffer = cv2.imencode(".jpg", webcam_frame)
        image_b64 = base64.b64encode(buffer).decode("utf-8")
        stream = analyze_image_stream(query=text_input, image_b64=image_b64)
    else:
        status_msg = "Thinking..."
        if mode == "vision":
            status_msg = "INFO: No image provided. Thinking..."
        chat_history[-1]["content"] = status_msg
        yield chat_history, None, ""
        stream = ask_agent_stream(user_query=text_input)
    ai_response_text = ""
    is_first_chunk = True
    for chunk in stream:
        if is_first_chunk:
            chat_history[-1]["content"] = ""
            is_first_chunk = False
        ai_response_text += chunk
        chat_history[-1]["content"] = ai_response_text
        yield chat_history, None, ""
    output_audio_file = get_unique_audio_filepath()
    audio_output_path = text_to_speech_with_elevenlabs(
        input_text=ai_response_text, output_filepath=output_audio_file
    )
    final_audio_player = (
        gr.Audio(value=audio_output_path, autoplay=True, visible=True)
        if audio_output_path
        else None
    )
    yield chat_history, final_audio_player, ""


# --- Professional UI Definition  ---
professional_css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
:root {
    --bg-primary: #111827; --bg-secondary: #1F2937; --accent-primary: #3B82F6;
    --accent-hover: #2563EB; --text-primary: #F9FAFB; --text-secondary: #9CA3AF;
    --border-color: #374151;
}
.gradio-container { font-family: 'Inter', sans-serif; background: var(--bg-primary); color: var(--text-primary); }
#app-title { color: var(--text-primary); text-align: center; font-size: 1.5rem; font-weight: 700; margin-bottom: 1rem; }
.gr-panel, .gr-tabitem { background: transparent !important; border: none !important; box-shadow: none !important; }
.gr-tabs > .tabs > .tabitem.selected { border-bottom: 2px solid var(--accent-primary) !important; color: var(--accent-primary) !important; }
#left-column, #right-column, #about-column {
    background-color: var(--bg-secondary); border: 1px solid var(--border-color);
    border-radius: 16px; padding: 1.5rem;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}
#chatbot { background-color: var(--bg-primary); border: 1px solid var(--border-color); border-radius: 12px; }
#chatbot .bubble-user { background: var(--accent-primary) !important; color: white; border-radius: 12px 12px 0 12px !important; }
#chatbot .bubble-bot { background: var(--bg-secondary) !important; border: 1px solid var(--border-color); border-radius: 12px 12px 12px 0 !important; }
#chatbot .bubble-bot .generating { color: var(--text-secondary); font-style: italic; }
.gr-button {
    background: var(--accent-primary); color: white; border-radius: 8px; border: none; font-weight: 600;
    box-shadow: 0 1px 3px 0 rgba(0,0,0,0.1), 0 1px 2px 0 rgba(0,0,0,0.06);
    transition: all 0.2s ease-in-out;
}
.gr-button:hover { background: var(--accent-hover); transform: translateY(-1px); }
#clear-button { background: var(--border-color); }
#clear-button:hover { background: #4B5563; }
textarea {
    background-color: var(--bg-primary) !important; border: 1px solid var(--border-color) !important;
    color: var(--text-primary) !important; border-radius: 8px !important;
}
textarea:focus { border-color: var(--accent-primary) !important; box-shadow: 0 0 0 2px var(--accent-primary) !important; }
footer { display: none !important; }
#output_audio_player { position: absolute; left: -9999px; height: 0; width: 0; overflow: hidden; }
"""

with gr.Blocks(theme=gr.themes.Default(), css=professional_css) as demo:
    gr.Markdown("<h1 id='app-title'>AI Vision Assistant</h1>")
    with gr.Tabs():
        with gr.TabItem("Live Assistant"):
            with gr.Row(equal_height=False, variant="compact"):
                with gr.Column(scale=2, elem_id="left-column"):
                    gr.Markdown("### Image Input (Webcam or Upload)")
                    webcam = gr.Image(
                        label=None,
                        type="numpy",
                        sources=["webcam", "upload"],
                        height=300,
                        show_label=False,
                    )
                    gr.Markdown("### Audio Input")
                    mic_input = gr.Audio(
                        label=None,
                        sources=["microphone"],
                        type="filepath",
                        show_label=False,
                    )
                with gr.Column(scale=3, elem_id="right-column"):
                    gr.Markdown("### 💬 Conversation")
                    chatbot = gr.Chatbot(
                        elem_id="chatbot",
                        label=None,
                        type="messages",
                        avatar_images=(None, "https://i.imgur.com/gAY4g3C.png"),
                        height=400,
                        placeholder="1. Snap or upload a picture.\n2. Speak or type your question.",
                        show_label=False,
                    )
                    with gr.Row():
                        text_input = gr.Textbox(
                            placeholder="Type your message here...",
                            container=False,
                            scale=6,
                        )
                        send_btn = gr.Button("Send", scale=1, variant="primary")
                        clear_btn = gr.Button(
                            "🗑️ Clear", elem_id="clear-button", scale=1
                        )
                    output_audio = gr.Audio(
                        autoplay=True, visible=True, elem_id="output_audio_player"
                    )

        with gr.TabItem("About"):
            with gr.Column(elem_id="about-column"):
                gr.Markdown(
                    """
                ## About AI Vision Assistant
                This application is a multi-modal AI assistant. It integrates several cutting-edge AI technologies to provide a seamless, interactive experience.
                ### Core Technologies
                - **Speech-to-Text:** Powered by Groq's ultra-fast Whisper model.
                - **Conversational AI:** Utilizes state-of-the-art models via LangChain for contextual chat.
                - **Vision Analysis:** Leverages a LLaVA model for real-time visual understanding.
                - **Text-to-Speech:** Features high-quality, natural voice output from ElevenLabs.
                - **Web Interface:** Built with Gradio and custom professional styling.
                """
                )

    # --- Event Wiring ---
    mic_input.stop_recording(
        fn=handle_audio_request,
        inputs=[mic_input, chatbot, webcam],
        outputs=[chatbot, output_audio, text_input],
        show_progress="full",
    )
    send_btn.click(
        fn=handle_text_request,
        inputs=[text_input, chatbot, webcam],
        outputs=[chatbot, output_audio, text_input],
        show_progress="full",
    )
    text_input.submit(
        fn=handle_text_request,
        inputs=[text_input, chatbot, webcam],
        outputs=[chatbot, output_audio, text_input],
        show_progress="full",
    )
    clear_btn.click(
        fn=clear_chat, inputs=[], outputs=[chatbot, output_audio, text_input]
    )

if __name__ == "__main__":
    demo.launch(debug=True)
