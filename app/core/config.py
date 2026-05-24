from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    claude_model: str = Field(default="claude-opus-4-7", description="Claude model to use")
    max_tokens: int = Field(default=4096, description="Maximum tokens for responses")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
