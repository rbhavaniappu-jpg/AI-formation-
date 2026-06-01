from llm import get_llm_response, execute_tool_call

class Agent:
    def __init__(self):
        self.messages = [
            {"role": "system", "content": "You are Jarvis, a helpful and powerful AI assistant that manages the user's system. You have tools available to execute shell commands, read, write, and list files. Use these tools to accomplish the user's requests. Be concise and helpful."}
        ]

    def chat(self, user_input: str) -> str:
        """
        Processes a user message, potentially invoking tools, and returns the final response.
        """
        self.messages.append({"role": "user", "content": user_input})

        while True:
            response_message = get_llm_response(self.messages)

            if not response_message:
                return "I'm sorry, I encountered an error communicating with my brain."

            self.messages.append(response_message)

            # Check if the LLM wants to call any tools
            if response_message.tool_calls:
                for tool_call in response_message.tool_calls:
                    tool_response = execute_tool_call(tool_call)

                    self.messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": tool_call.function.name,
                        "content": tool_response,
                    })
                # After executing tools, loop back to send the tool outputs to the LLM
            else:
                # No tools to call, this is the final response
                return response_message.content
