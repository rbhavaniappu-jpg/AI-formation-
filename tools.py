import subprocess
import os
import base64
import mimetypes
import psutil
import uuid
import sys
import shlex
import inspect
import functools
from typing import Union
from memory import save_memory, recall_memories, query_memories
from audio import speech_to_text, text_to_speech
from duckduckgo_search import DDGS

# Registry for tools
TOOLS = []
AVAILABLE_FUNCTIONS = {}

def tool(func):
    """
    Decorator to register a function as a tool for the AI agent.
    Automatically generates the OpenAI function specification.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    # Extract function information
    name = func.__name__
    docstring = func.__doc__.strip() if func.__doc__ else ""
    # Use the first line of the docstring as the description
    description = docstring.split('\n')[0] if docstring else "No description provided."

    sig = inspect.signature(func)
    properties = {}
    required = []

    for param_name, param in sig.parameters.items():
        # Map Python types to JSON schema types
        annotation = param.annotation

        # Handle Optional/Union types
        if hasattr(annotation, '__origin__') and annotation.__origin__ is Union:
            # Extract the non-None type if possible
            args = [arg for arg in annotation.__args__ if arg is not type(None)]
            if args:
                annotation = args[0]

        if annotation == int:
            param_type = "integer"
        elif annotation == float:
            param_type = "number"
        elif annotation == bool:
            param_type = "boolean"
        elif annotation == list or (hasattr(annotation, '__origin__') and annotation.__origin__ is list):
            param_type = "array"
        elif annotation == dict or (hasattr(annotation, '__origin__') and annotation.__origin__ is dict):
            param_type = "object"
        else:
            param_type = "string"

        properties[param_name] = {"type": param_type}

        # If no default value, it's required
        if param.default == inspect.Parameter.empty:
            required.append(param_name)

    tool_def = {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
            },
        },
    }

    if required:
        tool_def["function"]["parameters"]["required"] = required

    TOOLS.append(tool_def)
    AVAILABLE_FUNCTIONS[name] = wrapper

    return wrapper

# Configuration for auto-approving commands
AUTO_APPROVE_COMMANDS = os.environ.get("AUTO_APPROVE_COMMANDS", "false").lower() == "true"

@tool
def run_shell_command(command: str) -> str:
    """
    Executes a shell command and returns the output. Requires user confirmation unless AUTO_APPROVE_COMMANDS is true.
    """
    print(f"\n⚠️  Jarvis wants to execute the following command:")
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
        result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error executing command: {e.stderr}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

@tool
def read_file(filepath: str) -> str:
    """Reads the content of a file."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {str(e)}"

@tool
def write_file(filepath: str, content: str) -> str:
    """Writes content to a file."""
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing to file {filepath}: {str(e)}"

@tool
def list_files(directory: str = ".") -> str:
    """Lists all files in a directory."""
    try:
        files = os.listdir(directory)
        return "\n".join(files)
    except Exception as e:
        return f"Error listing files in {directory}: {str(e)}"

@tool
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

@tool
def web_search(query: str) -> str:
    """Performs a web search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            if not results:
                return f"No web results found for '{query}'."
            formatted_results = "\n\n".join([f"Title: {r['title']}\nSnippet: {r['body']}\nURL: {r['href']}" for r in results])
            return f"Web search results for '{query}':\n\n{formatted_results}"
    except Exception as e:
        return f"Error performing web search: {str(e)}"

@tool
def launch_application(app_name: str) -> str:
    """Attempts to launch an application by name securely."""
    try:
        # Use shlex to split the app name and avoid shell injection
        args = shlex.split(app_name)
        subprocess.Popen(args)
        return f"Successfully launched {app_name}."
    except Exception as e:
        return f"Error launching {app_name}: {str(e)}"

@tool
def remember_fact(fact: str) -> str:
    """Saves a fact to long-term memory."""
    return save_memory(fact)

@tool
def list_memories() -> str:
    """Recalls all facts from long-term memory."""
    return recall_memories()

@tool
def search_memories(query: str) -> str:
    """Searches long-term memory for relevant facts."""
    return query_memories(query)

@tool
def transcribe_audio(filepath: str) -> str:
    """Transcribes an audio file to text."""
    return speech_to_text(filepath)

@tool
def speak_text(text: str, output_filepath: str = None) -> str:
    """Converts text to an audio file."""
    if not output_filepath:
        if not os.path.exists("static"):
            os.makedirs("static")
        output_filepath = f"static/voice_{uuid.uuid4().hex[:8]}.mp3"
    return text_to_speech(text, output_filepath)

@tool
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
            messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}}]}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error analyzing image: {str(e)}"
