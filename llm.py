import os
import json
from openai import OpenAI
from tools import TOOLS, AVAILABLE_FUNCTIONS

# Initialize the OpenAI client
# It will automatically pick up the OPENAI_API_KEY environment variable if set
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your-api-key-here"))


def get_llm_response(messages: list) -> dict:
    """
    Sends the messages to the LLM and returns the response message.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o",  # You can change this to gpt-3.5-turbo if you prefer
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        return response.choices[0].message
    except Exception as e:
        print(f"Error communicating with LLM: {str(e)}")
        return None


def execute_tool_call(tool_call) -> str:
    """
    Executes a specific tool call requested by the LLM and returns the result.
    """
    function_name = tool_call.function.name
    function_to_call = AVAILABLE_FUNCTIONS.get(function_name)

    if not function_to_call:
        return f"Error: Tool {function_name} not found."

    try:
        function_args = json.loads(tool_call.function.arguments)
        print(f"🛠️  Executing: {function_name}({function_args})")
        function_response = function_to_call(**function_args)
        return str(function_response)
    except json.JSONDecodeError:
        return f"Error: Could not decode arguments for tool {function_name}."
    except Exception as e:
        return f"Error executing tool {function_name}: {str(e)}"
