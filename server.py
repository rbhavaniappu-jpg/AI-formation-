import os
import shutil
import uuid
import time
import threading
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from agent import Agent
from audio import speech_to_text, text_to_speech

app = FastAPI()

# Serve static files
if not os.path.exists("static"):
    os.makedirs("static")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Lazy initialization of Jarvis
_jarvis = None

def get_jarvis():
    global _jarvis
    if _jarvis is None:
        if not os.environ.get("OPENAI_API_KEY"):
            class MockAgent:
                def chat(self, message):
                    return f"MOCK RESPONSE: I received your message: '{message}'. (OPENAI_API_KEY is not set)"
            _jarvis = MockAgent()
        else:
            _jarvis = Agent()
    return _jarvis

def cleanup_static_files():
    """Background task to remove old voice files."""
    while True:
        try:
            now = time.time()
            for f in os.listdir("static"):
                if f.startswith("voice_") and f.endswith(".mp3"):
                    filepath = os.path.join("static", f)
                    if os.stat(filepath).st_mtime < now - 3600: # 1 hour old
                        os.remove(filepath)
        except Exception:
            pass
        time.sleep(600) # Every 10 mins

threading.Thread(target=cleanup_static_files, daemon=True).start()

@app.get("/", response_class=HTMLResponse)
async def read_root():
    index_path = os.path.join("static", "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r") as f:
            return f.read()
    return "<h1>Jarvis Frontend Not Found</h1>"

@app.post("/chat")
async def chat(message: str = Form(...)):
    jarvis = get_jarvis()
    response = jarvis.chat(message)
    return {"response": response}

@app.post("/audio-chat")
async def audio_chat(audio: UploadFile = File(...)):
    temp_filepath = f"temp_{uuid.uuid4().hex}_{audio.filename}"
    with open(temp_filepath, "wb") as buffer:
        shutil.copyfileobj(audio.file, buffer)

    text = speech_to_text(temp_filepath)
    os.remove(temp_filepath)

    if text.startswith("Error"):
        return {"error": text}

    jarvis = get_jarvis()
    response = jarvis.chat(text)
    return {"transcript": text, "response": response}

@app.get("/tts")
async def get_tts(text: str):
    filename = f"voice_{uuid.uuid4().hex[:8]}.mp3"
    output_path = os.path.join("static", filename)
    try:
        text_to_speech(text, output_path)
        return {"url": f"/static/{filename}"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
