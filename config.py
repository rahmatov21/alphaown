import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
from typing import Optional

@dataclass
class Config:
    """Configuration settings for the AI agent."""
    # Read API key from environment, but it can be overridden
    openrouter_api_key: Optional[str] = os.environ.get("OPENROUTER_API_KEY")
    base_url: str = "https://openrouter.ai/api/v1"
    model_name: str = "openrouter/owl-alpha" # Default model
    temperature: float = 0.0
    max_tokens: int = 8000

    def update_model(self, new_model: str):
        """Update the model name during runtime."""
        self.model_name = new_model
        
    def validate(self):
        """Validate that essential config like API key is present."""
        if not self.openrouter_api_key:
            raise ValueError("OPENROUTER_API_KEY is not set. Please set the environment variable or configure it in code.")

# Global config instance
config = Config()
