import json
from typing import List, Dict, Any
from pathlib import Path
from prompts import SYSTEM_PROMPT

class ConversationMemory:
    """Manages the conversation history for the AI Agent."""
    
    def __init__(self):
        self.messages: List[Dict[str, Any]] = []
        self.reset()
        
    def reset(self):
        """Clears the history and re-adds the system prompt."""
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
    def update_system_prompt(self, new_prompt: str):
        """Updates the system prompt in the current session."""
        if self.messages and self.messages[0].get("role") == "system":
            self.messages[0]["content"] = new_prompt
        else:
            self.messages.insert(0, {"role": "system", "content": new_prompt})
        
    def add_user_message(self, content: str):
        """Adds a user message."""
        self.messages.append({"role": "user", "content": content})
        
    def add_assistant_message(self, content: str = None, tool_calls: List[Any] = None):
        """Adds an assistant message, optionally with tool calls."""
        message = {"role": "assistant"}
        if content:
            message["content"] = content
        if tool_calls:
            # We store the raw tool calls representation expected by the API
            message["tool_calls"] = tool_calls
        self.messages.append(message)
        
    def add_tool_message(self, tool_call_id: str, name: str, content: str):
        """Adds a tool response message."""
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": name,
            "content": content
        })
        
    def get_messages(self) -> List[Dict[str, Any]]:
        """Returns the current list of messages."""
        return self.messages
        
    def save_to_json(self, filepath: str = "chat_history.json") -> str:
        """Saves the conversation history to a JSON file."""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, indent=2, ensure_ascii=False)
            return f"Successfully saved chat history to {filepath}"
        except Exception as e:
            return f"Failed to save chat history: {e}"
