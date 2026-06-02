import subprocess
import os
import base64
import mimetypes
import psutil
import uuid
import sys
import shlex
from memory import save_memory, recall_memories, query_memories
from audio import speech_to_text, text_to_speech
from duckduckgo_search import DDGS

# Configuration for auto-approving commands
AUTO_APPROVE_COMMANDS = os.environ.get(
    "AUTO_APPROVE_COMMANDS", "false").lower() == "true"


def run_shell_command(command: str) -> str:
    """
    Executes a shell command and returns the output. Requires user confirmation unless AUTO_APPROVE_COMMANDS is true.
    """
    print("\n⚠️  Jarvis wants to execute the following command:")
    print(f"    > {command}")

    if AUTO_APPROVE_COMMANDS:
        print("Auto-approving execution...")
    else:
        if not sys.stdin.isatty():
            return "Error: Cannot request confirmation in a non-interactive environment. Please set AUTO_APPROVE_COMMANDS=true."

        while True:
            try:
                user_input = input("Allow execution? (y/n): ").strip().lower()
                if user_input in ['y', 'yes']:
                    break
                elif user_input in ['n', 'no']:
                    return "Execution cancelled by user."
                else:
                    print("Please enter 'y' or 'n'.")
            except EOFError:
                return "Execution cancelled (EOF)."

    try:
        # Still using shell=True but with warning and explicit user confirmation
        result = subprocess.run(command, shell=True,
                                capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error executing command: {e.stderr}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


def read_file(filepath: str) -> str:
    """Reads the content of a file."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {str(e)}"


def write_file(filepath: str, content: str) -> str:
    """Writes content to a file."""
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing to file {filepath}: {str(e)}"


def list_files(directory: str = ".") -> str:
    """Lists all files in a directory."""
    try:
        files = os.listdir(directory)
        return "\n".join(files)
    except Exception as e:
        return f"Error listing files in {directory}: {str(e)}"


def get_system_stats() -> str:
    """Returns CPU, RAM, and Disk usage."""
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        stats = (
            f"System Statistics:\n"
            f"- CPU Usage: {cpu_percent}%\n"
            f"- RAM Usage: {memory.percent}% (Used: {memory.used / (1024**3):.2f}GB)\n"
            f"- Disk Usage (/): {disk.percent}% (Used: {disk.used / (1024**3):.2f}GB)"
        )
        return stats
    except Exception as e:
        return f"Error retrieving system stats: {str(e)}"


def web_search(query: str) -> str:
    """Performs a web search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            if not results:
                return f"No web results found for '{query}'."
            formatted_results = "\n\n".join(
                [f"Title: {r['title']}\nSnippet: {r['body']}\nURL: {r['href']}" for r in results])
            return f"Web search results for '{query}':\n\n{formatted_results}"
    except Exception as e:
        return f"Error performing web search: {str(e)}"


def launch_application(app_name: str) -> str:
    """Attempts to launch an application by name securely."""
    try:
        # Use shlex to split the app name and avoid shell injection
        args = shlex.split(app_name)
        subprocess.Popen(args)
        return f"Successfully launched {app_name}."
    except Exception as e:
        return f"Error launching {app_name}: {str(e)}"


def remember_fact(fact: str) -> str:
    """Saves a fact to long-term memory."""
    return save_memory(fact)


def list_memories() -> str:
    """Recalls all facts from long-term memory."""
    return recall_memories()


def search_memories(query: str) -> str:
    """Searches long-term memory for relevant facts."""
    return query_memories(query)


def transcribe_audio(filepath: str) -> str:
    """Transcribes an audio file to text."""
    return speech_to_text(filepath)


def speak_text(text: str, output_filepath: str = None) -> str:
    """Converts text to an audio file."""
    if not output_filepath:
        output_filepath = f"static/voice_{uuid.uuid4().hex[:8]}.mp3"
    return text_to_speech(text, output_filepath)


def analyze_image(filepath: str, prompt: str) -> str:
    """Analyzes an image using GPT-4o vision."""
    if not os.path.exists(filepath):
        return f"Error: Image file {filepath} not found."
    try:
        mime_type, _ = mimetypes.guess_type(filepath)
        if not mime_type or not mime_type.startswith('image/'):
            return f"Error: File {filepath} does not appear to be an image."
        with open(filepath, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
        from openai import OpenAI
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {
                "type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}]}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error analyzing image: {str(e)}"


TOOLS = [
    {"type": "function", "function": {"name": "run_shell_command", "description": "Executes a shell command.",
                                      "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "read_file", "description": "Reads a file.", "parameters": {
        "type": "object", "properties": {"filepath": {"type": "string"}}, "required": ["filepath"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Writes to a file.", "parameters": {"type": "object",
                                                                                                               "properties": {"filepath": {"type": "string"}, "content": {"type": "string"}}, "required": ["filepath", "content"]}}},
    {"type": "function", "function": {"name": "list_files", "description": "Lists files.",
                                      "parameters": {"type": "object", "properties": {"directory": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "get_system_stats",
                                      "description": "Get system stats.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "web_search", "description": "Search the web.", "parameters": {
        "type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "launch_application", "description": "Launch an application.",
                                      "parameters": {"type": "object", "properties": {"app_name": {"type": "string"}}, "required": ["app_name"]}}},
    {"type": "function", "function": {"name": "remember_fact", "description": "Save to memory.",
                                      "parameters": {"type": "object", "properties": {"fact": {"type": "string"}}, "required": ["fact"]}}},
    {"type": "function", "function": {"name": "list_memories",
                                      "description": "List all memories.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "search_memories", "description": "Search memories.",
                                      "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "transcribe_audio", "description": "Transcribe audio.", "parameters": {
        "type": "object", "properties": {"filepath": {"type": "string"}}, "required": ["filepath"]}}},
    {"type": "function", "function": {"name": "speak_text", "description": "Text to speech.", "parameters": {
        "type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}}},
    {"type": "function", "function": {"name": "analyze_image", "description": "Analyze image.", "parameters": {"type": "object",
                                                                                                               "properties": {"filepath": {"type": "string"}, "prompt": {"type": "string"}}, "required": ["filepath", "prompt"]}}},
]

AVAILABLE_FUNCTIONS = {
    "run_shell_command": run_shell_command,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "get_system_stats": get_system_stats,
    "web_search": web_search,
    "launch_application": launch_application,
    "remember_fact": remember_fact,
    "list_memories": list_memories,
    "search_memories": search_memories,
    "transcribe_audio": transcribe_audio,
    "speak_text": speak_text,
    "analyze_image": analyze_image,
}
