import os
import sys
from unittest.mock import MagicMock, patch

# Define a simple class to act as a message
class MockMessage:
    def __init__(self, content, tool_calls=None):
        self.content = content
        self.tool_calls = tool_calls

# Mocking OpenAI before any imports that use it
mock_openai = MagicMock()
sys.modules['openai'] = mock_openai

import agent
from memory import save_memory

def test_jarvis_full():
    print("Starting Jarvis Full Integration Test...")

    # 1. Test Memory Recall and Reasoning
    call_1 = MagicMock()
    call_1.id = "call_1"
    call_1.function.name = "search_memories"
    call_1.function.arguments = '{"query": "favorite color"}'

    msg_1 = MockMessage("I should search my memories to see what the user's favorite color is.", [call_1])
    msg_2 = MockMessage("Your favorite color is blue, as I remember.", [])

    with patch('agent.get_llm_response') as mock_get_llm:
        mock_get_llm.side_effect = [msg_1, msg_2]

        jarvis = agent.Agent()
        save_memory("The user's favorite color is blue.")

        print("\n--- Testing Memory Search Loop ---")
        response = jarvis.chat("What is my favorite color?")
        print(f"Jarvis Response: {response}")

        # 2. Test Audio Tool Call
        call_2 = MagicMock()
        call_2.id = "call_2"
        call_2.function.name = "transcribe_audio"
        call_2.function.arguments = '{"filepath": "test.mp3"}'

        msg_audio_1 = MockMessage("I'll transcribe that audio file for you.", [call_2])
        msg_audio_2 = MockMessage("The transcription is: 'Hello world'.", [])

        # Resetting the mock for the new test case
        mock_get_llm.side_effect = [msg_audio_1, msg_audio_2]

        with patch('tools.speech_to_text') as mock_stt:
            mock_stt.return_value = "Hello world"
            with open("test.mp3", "w") as f:
                f.write("dummy")

            jarvis_audio = agent.Agent()
            print("\n--- Testing Audio Transcription Loop ---")
            response = jarvis_audio.chat("Transcribe test.mp3 for me.")
            print(f"Jarvis Response: {response}")

            os.remove("test.mp3")

if __name__ == "__main__":
    test_jarvis_full()
