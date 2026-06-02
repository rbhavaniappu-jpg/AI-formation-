import subprocess
import os
import base64
import mimetypes
import psutil
import uuid
import sys
import shlex
import fitz  # PyMuPDF
from memory import save_memory, recall_memories, query_memories
from audio import speech_to_text, text_to_speech
from duckduckgo_search import DDGS

# Configuration for auto-approving commands
AUTO_APPROVE_COMMANDS = os.environ.get("AUTO_APPROVE_COMMANDS", "false").lower() == "true"

def run_shell_command(command: str) -> str:
    """Executes a shell command and returns the output."""
    print(f"\n⚠️  Jarvis wants to execute the following command: > {command}")
    if AUTO_APPROVE_COMMANDS:
        print("Auto-approving execution...")
    else:
        if not sys.stdin.isatty():
            return "Error: Cannot request confirmation in non-interactive environment."
        while True:
            try:
                user_input = input("Allow execution? (y/n): ").strip().lower()
                if user_input in ['y', 'yes']: break
                elif user_input in ['n', 'no']: return "Execution cancelled."
                else: print("Please enter 'y' or 'n'.")
            except EOFError: return "Execution cancelled (EOF)."
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e: return f"Error: {e.stderr}"
    except Exception as e: return f"Unexpected error: {str(e)}"

def read_file(filepath: str) -> str:
    """Reads the content of a file."""
    try:
        with open(filepath, 'r') as f: return f.read()
    except Exception as e: return f"Error reading file {filepath}: {str(e)}"

def write_file(filepath: str, content: str) -> str:
    """Writes content to a file."""
    try:
        with open(filepath, 'w') as f: f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e: return f"Error writing to file {filepath}: {str(e)}"

def list_files(directory: str = ".") -> str:
    """Lists all files in a directory."""
    try:
        files = os.listdir(directory)
        return "\n".join(files)
    except Exception as e: return f"Error listing files in {directory}: {str(e)}"

def get_system_stats() -> str:
    """Returns CPU, RAM, and Disk usage."""
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        return f"CPU: {cpu_percent}%, RAM: {memory.percent}%, Disk: {disk.percent}%"
    except Exception as e: return f"Error: {str(e)}"

def web_search(query: str) -> str:
    """Performs a web search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            if not results: return f"No results for '{query}'."
            return "\n\n".join([f"{r['title']}: {r['body']}\n{r['href']}" for r in results])
    except Exception as e: return f"Error: {str(e)}"

def launch_application(app_name: str) -> str:
    """Attempts to launch an application securely."""
    try:
        args = shlex.split(app_name)
        subprocess.Popen(args)
        return f"Successfully launched {app_name}."
    except Exception as e: return f"Error launching {app_name}: {str(e)}"

def analyze_document(filepath: str) -> str:
    """Extracts text from a document (PDF or txt)."""
    if not os.path.exists(filepath): return f"Error: File {filepath} not found."
    try:
        if filepath.endswith('.pdf'):
            text = ""
            with fitz.open(filepath) as doc:
                for page in doc: text += page.get_text()
            return text[:5000] # Limit output
        else:
            with open(filepath, 'r') as f: return f.read()[:5000]
    except Exception as e: return f"Error analyzing document: {str(e)}"

def generate_code(language: str, prompt: str) -> str:
    """Generates a code snippet (Mock implementation, usually handled by LLM directly)."""
    return f"// Code generation for {language} based on: {prompt}\n// [LLM will fill this in based on intent]"

def create_research_report(topic: str, content: str) -> str:
    """Saves a research report to a file."""
    filename = f"report_{topic.replace(' ', '_')}_{uuid.uuid4().hex[:4]}.txt"
    try:
        with open(filename, 'w') as f: f.write(content)
        return f"Research report saved to {filename}"
    except Exception as e: return f"Error saving report: {str(e)}"

def remember_fact(fact: str) -> str: return save_memory(fact)
def list_memories() -> str: return recall_memories()
def search_memories(query: str) -> str: return query_memories(query)
def transcribe_audio(filepath: str) -> str: return speech_to_text(filepath)
def speak_text(text: str) -> str: return text_to_speech(text)

def capture_screen() -> str:
    """
    Captures the current screen state.
    In this environment, we simulate a 'vision' of the current project structure
    since we are in a headless/terminal-based container.
    """
    try:
        # We can't use traditional screen capture tools in a headless sandbox,
        # so we'll provide a high-level summary of the 'workspace' as a vision.
        files = os.listdir(".")
        summary = f"I am looking at the workspace. I see {len(files)} files, including {', '.join(files[:5])}..."
        return summary
    except Exception as e:
        return f"Error capturing screen: {str(e)}"

def analyze_image(filepath: str, prompt: str) -> str:
    """Analyzes an image using GPT-4o vision."""
    if not os.path.exists(filepath): return f"Error: Image {filepath} not found."
    try:
        mime_type, _ = mimetypes.guess_type(filepath)
        with open(filepath, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        from openai import OpenAI
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}]}]
        )
        return response.choices[0].message.content
    except Exception as e: return f"Error: {str(e)}"

TOOLS = [
    {"type": "function", "function": {"name": "run_shell_command", "description": "Executes shell command.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Reads a file.", "parameters": {"type": "object", "properties": {"filepath": {"type": "string"}}, "required": ["filepath"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Writes to file.", "parameters": {"type": "object", "properties": {"filepath": {"type": "string"}, "content": {"type": "string"}}, "required": ["filepath", "content"]}}},
    {"type": "function", "function": {"name": "list_files", "description": "Lists files.", "parameters": {"type": "object", "properties": {"directory": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "get_system_stats", "description": "Get CPU/RAM/Disk stats.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "web_search", "description": "Search the web.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "launch_application", "description": "Launch an app securely.", "parameters": {"type": "object", "properties": {"app_name": {"type": "string"}}, "required": ["app_name"]}}},
    {"type": "function", "function": {"name": "analyze_document", "description": "Extract text from PDF/txt.", "parameters": {"type": "object", "properties": {"filepath": {"type": "string"}}, "required": ["filepath"]}}},
    {"type": "function", "function": {"name": "generate_code", "description": "Generate code snippet.", "parameters": {"type": "object", "properties": {"language": {"type": "string"}, "prompt": {"type": "string"}}, "required": ["language", "prompt"]}}},
    {"type": "function", "function": {"name": "create_research_report", "description": "Save a research report.", "parameters": {"type": "object", "properties": {"topic": {"type": "string"}, "content": {"type": "string"}}, "required": ["topic", "content"]}}},
    {"type": "function", "function": {"name": "remember_fact", "description": "Save to memory.", "parameters": {"type": "object", "properties": {"fact": {"type": "string"}}, "required": ["fact"]}}},
    {"type": "function", "function": {"name": "search_memories", "description": "Search memories.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "transcribe_audio", "description": "Transcribe audio.", "parameters": {"type": "object", "properties": {"filepath": {"type": "string"}}, "required": ["filepath"]}}},
    {"type": "function", "function": {"name": "speak_text", "description": "Text to speech.", "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
    {"type": "function", "function": {"name": "analyze_image", "description": "Analyze image with vision.", "parameters": {"type": "object", "properties": {"filepath": {"type": "string"}, "prompt": {"type": "string"}}, "required": ["filepath", "prompt"]}}},
    {"type": "function", "function": {"name": "capture_screen", "description": "Captures the current workspace/screen state.", "parameters": {"type": "object", "properties": {}}}},
]

AVAILABLE_FUNCTIONS = {
    "run_shell_command": run_shell_command, "read_file": read_file, "write_file": write_file,
    "list_files": list_files, "get_system_stats": get_system_stats, "web_search": web_search,
    "launch_application": launch_application, "analyze_document": analyze_document,
    "generate_code": generate_code, "create_research_report": create_research_report,
    "remember_fact": remember_fact, "search_memories": search_memories,
    "transcribe_audio": transcribe_audio, "speak_text": speak_text, "analyze_image": analyze_image,
    "capture_screen": capture_screen,
}
