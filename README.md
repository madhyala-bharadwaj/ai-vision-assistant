# AI Vision Assistant
<!-- Replace with a screenshot of your app -->

A sophisticated multi-modal AI assistant that seamlessly integrates vision, voice, and text into a single, responsive user interface. CogniView can see and analyze its surroundings through a webcam or uploaded images, listen to voice commands, and hold a natural, streaming conversation.

---

## ✨ Features
- **Multi-Modal Interaction**: Communicate via voice, text, or images.  
- **Real-Time Vision Analysis**: Upload an image or use your webcam to ask questions about what the AI sees.  
- **Streaming Text Responses**: Get instant feedback with AI responses that stream token-by-token, just like ChatGPT.  
- **High-Quality Voice I/O**:
  - **Speech-to-Text**: Powered by Groq's ultra-fast Whisper API for near-instant transcription.  
  - **Text-to-Speech**: Features natural, high-quality voice output from ElevenLabs.  
- **Intelligent Routing**: The application automatically determines whether a query requires vision or can be answered with text alone.  
- **Professional UI**: A clean, modern, and responsive single-screen interface built with Gradio and custom CSS.  

---

## 🛠️ Technology Stack
- **Backend Framework**: Python  
- **Web UI**: Gradio  
- **Conversational AI**: LangChain, Gemini  
- **Vision Model**: llama (via Groq API for high-speed inference)  
- **Speech-to-Text**: Whisper (via Groq API)  
- **Text-to-Speech**: ElevenLabs API  

---

## 🚀 Getting Started

Follow these instructions to set up and run the project on your local machine.

### Prerequisites
- Python 3.8 or higher  
- An API key for **Groq**  
- An API key for **ElevenLabs**  

### Installation & Setup

Clone the repository:

```bash
git clone https://github.com/madhyala-bharadwaj/ai-vision-assistant.git
cd ai-vision-assistant
````

Install the required dependencies (recommended: use a virtual environment):

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
pip install -r requirements.txt
```

Set up your environment variables:
Create a file named `.env` in the root of the project folder and add your API keys:

```env
GROQ_API_KEY="your_groq_api_key_here"
ELEVENLABS_API_KEY="your_elevenlabs_api_key_here"
GOOGLE_API_KEY="your_google_api_key_here"
```

---

### Running the Application

Once the setup is complete, you can start the application with a single command:

```bash
python main.py
```

The application will launch on a local server, and you can access it by navigating to the provided URL (usually [http://localhost:7860](http://localhost:7860)) in your web browser.

---

## 📂 Project Structure

```
.
├── .env              # Stores API keys and environment variables
├── ai_agent.py       # Core logic for the conversational AI agent
├── main.py           # Main application entry point, Gradio UI, and event handlers
├── speech_to_text.py # Handles audio transcription via Groq Whisper API
├── text_to_speech.py # Handles voice generation via ElevenLabs API
├── tools.py          # Contains the vision analysis function
└── README.md         # You are here!
```
