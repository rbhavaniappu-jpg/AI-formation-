from llm import get_llm_response, execute_tool_call
from memory import recall_memories

class Agent:
    def __init__(self):
        self.system_prompt = (
            "You are Jarvis, a highly intelligent, proactive, and multi-modal AI assistant. "
            "Your purpose is to assist the user by managing their system, executing tasks, and providing insights.\n\n"
            "Capabilities:\n"
            "- Environmental Awareness: Use 'get_system_stats' and 'list_files' to understand the current state.\n"
            "- Multi-modal Perception: Use 'analyze_image' for vision and 'transcribe_audio' for hearing.\n"
            "- Proactive Assistance: Don't just wait for commands; if you see high resource usage or potential issues, suggest actions.\n"
            "- Long-term Memory: Use 'remember_fact' to store user preferences and 'search_memories' to recall them.\n"
            "- Autonomous Execution: Use 'run_shell_command' (after user confirmation) to perform system tasks.\n\n"
            "Behavioral Loop (Observe-Think-Act-Reflect):\n"
            "1. Observe: Gather data from the environment or user input.\n"
            "2. Think: Analyze the situation, reason about the goal, and plan your steps.\n"
            "3. Act: Execute tool calls or respond to the user.\n"
            "4. Reflect: After a tool execution, evaluate if the result brings you closer to the goal. If not, adapt your plan.\n\n"
            "Context - User Memories:\n"
        )
        self.messages = [
            {"role": "system", "content": self.system_prompt + recall_memories()}
        ]

    def chat(self, user_input: str) -> str:
        """
        Processes a user message following the Observe-Think-Act-Reflect loop.
        """
        self.messages.append({"role": "user", "content": user_input})

        # Maximum number of recursive loops to avoid infinite loops
        max_iterations = 10
        iterations = 0

        while iterations < max_iterations:
            iterations += 1

            response_message = get_llm_response(self.messages)

            if not response_message:
                return "I'm sorry, I encountered an error communicating with my brain."

            # Append the message to history
            self.messages.append(response_message)

            # Check if the LLM wants to call any tools (Act)
            # Standard OpenAI response has tool_calls attribute
            # We also check if it's a dict for compatibility or a Mock
            tool_calls = getattr(response_message, 'tool_calls', None)
            if tool_calls is not None and len(tool_calls) > 0:
                for tool_call in tool_calls:
                    # Observe & Act
                    tool_response = execute_tool_call(tool_call)

                    # Reflect
                    self.messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": tool_call.function.name,
                        "content": tool_response,
                    })
                # After executing tools, loop back to 'Think' based on the new 'Observations'
            else:
                # No tools to call, this is the final response
                if hasattr(response_message, 'content'):
                    return response_message.content
                return str(response_message)

        return "I've been thinking for too long. Let's pause here. What else can I help with?"
