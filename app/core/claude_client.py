import anthropic
from app.core.config import settings


class ClaudeClient:
    """Wrapper around the Anthropic client for clean API interactions."""

    def __init__(self):
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model
        self.max_tokens = settings.max_tokens

    def ask(self, system: str, user: str, max_tokens: int = None) -> str:
        """
        Send a message to Claude and return the text response.

        Args:
            system: The system prompt defining Claude's behavior
            user: The user message/query
            max_tokens: Override default max tokens if provided

        Returns:
            The text content of Claude's response

        Raises:
            anthropic.APIError: Re-raised with a user-friendly message
        """
        tokens = max_tokens or self.max_tokens

        try:
            response = self._client.messages.create(
                model=self.model,
                max_tokens=tokens,
                system=system,
                messages=[
                    {"role": "user", "content": user}
                ],
            )
            # Extract text from the response content
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        except anthropic.AuthenticationError:
            raise RuntimeError(
                "Authentication failed. Check your ANTHROPIC_API_KEY in .env"
            )
        except anthropic.RateLimitError:
            raise RuntimeError(
                "Rate limit exceeded. Please wait a moment and try again."
            )
        except anthropic.BadRequestError as e:
            raise RuntimeError(f"Bad request: {e.message}")
        except anthropic.APIStatusError as e:
            if e.status_code >= 500:
                raise RuntimeError(
                    f"Anthropic server error ({e.status_code}). Please try again later."
                )
            raise RuntimeError(f"API error: {e.message}")
        except anthropic.APIConnectionError:
            raise RuntimeError(
                "Could not connect to Anthropic API. Check your internet connection."
            )
