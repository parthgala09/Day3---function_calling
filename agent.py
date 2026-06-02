"""
Customer Service Agent powered by OpenAI.
Handles tool calling and multi-turn conversations.
"""

import json
import os
from typing import Optional
import openai
from tools_registry import FUNCTIONS, TOOL_MAPPING


class CustomerServiceAgent:
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4.1-mini"):
        """
        Initialize the customer service agent.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model_name: OpenAI chat model to use
        """
        if api_key is None:
            api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError("OPENAI_API_KEY not set. Please set it in .env or pass it as an environment variable.")

        openai.api_key = api_key
        self.model_name = model_name
        self.chat_history = [
            {
                "role": "system",
                "content": (
                    "You are a helpful customer service agent. Use the available tools to help customers with their orders, "
                    "shipping status, refund policies, and other inquiries. Always be polite and professional. "
                    "If a customer's issue cannot be resolved with the available tools, ask the customer for clarification."
                ),
            }
        ]

    def process_message(self, user_message: str) -> str:
        """
        Process a user message and return the agent's response.
        
        Args:
            user_message: The customer's message
            
        Returns:
            The agent's response
        """
        self.chat_history.append({"role": "user", "content": user_message})

        while True:
            response = openai.ChatCompletion.create(
                model=self.model_name,
                messages=self.chat_history,
                functions=FUNCTIONS,
                function_call="auto",
                temperature=0.7,
            )

            message = response.choices[0].message
            function_call = message.get("function_call")

            if function_call:
                function_name = function_call.get("name")
                arguments = function_call.get("arguments") or "{}"
                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                tool = TOOL_MAPPING.get(function_name)
                if tool is None:
                    function_response = {"error": f"Unknown tool: {function_name}"}
                else:
                    try:
                        function_response = tool(**arguments)
                    except Exception as e:
                        function_response = {"error": str(e)}

                self.chat_history.append(
                    {
                        "role": "assistant",
                        "content": None,
                        "function_call": {
                            "name": function_name,
                            "arguments": json.dumps(arguments),
                        },
                    }
                )
                self.chat_history.append(
                    {
                        "role": "function",
                        "name": function_name,
                        "content": json.dumps(function_response),
                    }
                )
                continue

            assistant_text = message.get("content", "")
            self.chat_history.append({"role": "assistant", "content": assistant_text})
            return assistant_text

    def reset_conversation(self):
        """Reset the conversation history."""
        self.chat_history = [
            {
                "role": "system",
                "content": (
                    "You are a helpful customer service agent. Use the available tools to help customers with their orders, "
                    "shipping status, refund policies, and other inquiries. Always be polite and professional. "
                    "If a customer's issue cannot be resolved with the available tools, ask the customer for clarification."
                ),
            }
        ]
