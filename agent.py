import threading
from llm import get_llm_response, execute_tool_call
from memory import recall_memories


class Agent:
    def __init__(self, max_history=15):
        self.max_history = max_history
        self.lock = threading.Lock()
        self.system_prompt_base = (
            "You are Jarvis, a highly intelligent, proactive, and multi-modal AI assistant. "
            "Your purpose is to assist the user by managing their system, executing tasks, and providing insights.\n\n"
            "Capabilities:\n"
            "- Environmental Awareness: Use 'get_system_stats' and 'list_files' to understand the current state.\n"
            "- Multi-modal Perception: Use 'analyze_image' for vision and 'transcribe_audio' for hearing.\n"
            "- Proactive Assistance: Don't just wait for commands; if you see high resource usage or potential issues, suggest actions.\n"
            "- Long-term Memory: Use 'remember_fact' to store user preferences and 'search_memories' to recall them.\n"
            "- Autonomous Execution: Use 'run_shell_command' to perform system tasks.\n\n"
            "Behavioral Loop (Observe-Think-Act-Reflect):\n"
            "1. Observe: Gather data from the environment or user input.\n"
            "2. Think: Analyze the situation, reason about the goal, and plan your steps.\n"
            "3. Act: Execute tool calls or respond to the user.\n"
            "4. Reflect: After a tool execution, evaluate if the result brings you closer to the goal. If not, adapt your plan.\n\n"
            "Context - User Memories:\n"
        )
        self.messages = [
            {"role": "system", "content": self.system_prompt_base + recall_memories()}
        ]

    def _prune_history(self):
        """Keeps the conversation history within max_history limits, preserving the system prompt."""
        if len(self.messages) > self.max_history:
            self.messages = [self.messages[0]] + \
                self.messages[-(self.max_history - 1):]

    def chat(self, user_input: str) -> str:
        """Processes a user message following the Observe-Think-Act-Reflect loop. Thread-safe."""
        with self.lock:
            self.messages.append({"role": "user", "content": user_input})
            self._prune_history()

            max_iterations = 10
            iterations = 0

            while iterations < max_iterations:
                iterations += 1
                response_message = get_llm_response(self.messages)

                if not response_message:
                    return "I'm sorry, I encountered an error communicating with my brain."

                self.messages.append(response_message)
                self._prune_history()

                if hasattr(response_message, 'tool_calls') and response_message.tool_calls:
                    for tool_call in response_message.tool_calls:
                        tool_response = execute_tool_call(tool_call)
                        self.messages.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": tool_call.function.name,
                            "content": tool_response,
                        })
                        self._prune_history()
                else:
                    if hasattr(response_message, 'content'):
                        return response_message.content
                    return str(response_message)

            return "I've been thinking for too long. Let's pause here. What else can I help with?"
