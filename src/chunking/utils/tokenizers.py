"""
Token counting utilities for chunking.

This module provides token counting functionality with support for multiple backends:
- tiktoken: OpenAI's tokenizer (default, most accurate for GPT models)
- simple: Simple whitespace-based tokenizer (fast, less accurate)
- transformers: HuggingFace tokenizers (requires transformers library)
"""

from enum import Enum
from functools import lru_cache
from typing import List, Optional

try:
    import tiktoken
    TIKTOKEN_AVAILABLE = True
except ImportError:
    TIKTOKEN_AVAILABLE = False


class TokenizerType(Enum):
    """Supported tokenizer backends."""
    TIKTOKEN = "tiktoken"
    SIMPLE = "simple"
    TRANSFORMERS = "transformers"


class TokenCounter:
    """
    Token counter with support for multiple backends.

    Example:
        >>> counter = TokenCounter(model_name="gpt-3.5-turbo")
        >>> count = counter.count_tokens("Hello, world!")
        >>> tokens = counter.split_by_tokens("This is a test.", chunk_size=5)
    """

    def __init__(
        self,
        model_name: str = "gpt-3.5-turbo",
        tokenizer_type: Optional[TokenizerType] = None
    ):
        """
        Initialize the token counter.

        Args:
            model_name: Model name for encoding selection (e.g., "gpt-3.5-turbo")
            tokenizer_type: Type of tokenizer to use (auto-detect if None)
        """
        self.model_name = model_name
        self.tokenizer_type = tokenizer_type or self._auto_detect_tokenizer()
        self._tokenizer = self._initialize_tokenizer()

    def _auto_detect_tokenizer(self) -> TokenizerType:
        """Auto-detect the best available tokenizer."""
        if TIKTOKEN_AVAILABLE:
            return TokenizerType.TIKTOKEN
        return TokenizerType.SIMPLE

    def _initialize_tokenizer(self) -> Any:
        """Initialize the appropriate tokenizer backend."""
        if self.tokenizer_type == TokenizerType.TIKTOKEN:
            if not TIKTOKEN_AVAILABLE:
                raise ImportError(
                    "tiktoken is not installed. Install with: pip install tiktoken"
                )
            return self._get_tiktoken_encoder(self.model_name)
        elif self.tokenizer_type == TokenizerType.SIMPLE:
            return None  # Simple tokenizer doesn't need initialization
        else:
            raise ValueError(f"Unsupported tokenizer type: {self.tokenizer_type}")

    @staticmethod
    @lru_cache(maxsize=8)
    def _get_tiktoken_encoder(model_name: str):
        """Get tiktoken encoder for a model (cached)."""
        try:
            return tiktoken.encoding_for_model(model_name)
        except KeyError:
            # Fallback to cl100k_base for unknown models
            return tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens in a text.

        Args:
            text: Text to count tokens for

        Returns:
            Number of tokens
        """
        if not text:
            return 0

        if self.tokenizer_type == TokenizerType.TIKTOKEN:
            return len(self._tokenizer.encode(text))
        elif self.tokenizer_type == TokenizerType.SIMPLE:
            return len(text.split())
        else:
            raise ValueError(f"Unsupported tokenizer type: {self.tokenizer_type}")

    def split_by_tokens(self, text: str, chunk_size: int) -> List[str]:
        """
        Split text into chunks of approximately chunk_size tokens.

        This is a simple implementation that splits by sentences first,
        then groups them to meet the chunk_size target.

        Args:
            text: Text to split
            chunk_size: Target size for each chunk in tokens

        Returns:
            List of text chunks
        """
        if not text:
            return []

        # Simple sentence splitting (will be improved in text_utils)
        sentences = text.replace(". ", ".|").replace("! ", "!|").replace("? ", "?|").split("|")
        
        chunks = []
        current_chunk = []
        current_tokens = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            sentence_tokens = self.count_tokens(sentence)

            if current_tokens + sentence_tokens > chunk_size and current_chunk:
                # Start new chunk
                chunks.append(" ".join(current_chunk))
                current_chunk = [sentence]
                current_tokens = sentence_tokens
            else:
                current_chunk.append(sentence)
                current_tokens += sentence_tokens

        # Add remaining chunk
        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def __str__(self) -> str:
        """String representation of the counter."""
        return f"TokenCounter({self.tokenizer_type.value}, model={self.model_name})"


# Convenience functions

@lru_cache(maxsize=16)
def get_tokenizer(model_name: str = "gpt-3.5-turbo") -> TokenCounter:
    """
    Get a cached tokenizer instance.

    Args:
        model_name: Model name for encoding selection

    Returns:
        TokenCounter instance
    """
    return TokenCounter(model_name=model_name)


def count_tokens(text: str, model_name: str = "gpt-3.5-turbo") -> int:
    """
    Quick token counting function.

    Args:
        text: Text to count tokens for
        model_name: Model name for encoding selection

    Returns:
        Number of tokens
    """
    tokenizer = get_tokenizer(model_name)
    return tokenizer.count_tokens(text)
