"""Tests for tokenizer utilities."""

import pytest
from chunking.utils.tokenizers import TokenCounter, TokenizerType, count_tokens, get_tokenizer


class TestTokenCounter:
    """Tests for TokenCounter class."""

    def test_create_counter(self):
        """Test creating a token counter."""
        counter = TokenCounter(model_name="gpt-3.5-turbo")
        assert counter.model_name == "gpt-3.5-turbo"
        assert counter.tokenizer_type in [TokenizerType.TIKTOKEN, TokenizerType.SIMPLE]

    def test_count_tokens_basic(self):
        """Test basic token counting."""
        counter = TokenCounter()
        count = counter.count_tokens("Hello, world!")
        assert count > 0
        assert isinstance(count, int)

    def test_count_tokens_empty(self):
        """Test counting tokens in empty string."""
        counter = TokenCounter()
        assert counter.count_tokens("") == 0

    def test_count_tokens_consistency(self):
        """Test that same text gives same count."""
        counter = TokenCounter()
        text = "This is a test sentence for token counting."
        count1 = counter.count_tokens(text)
        count2 = counter.count_tokens(text)
        assert count1 == count2

    def test_split_by_tokens(self):
        """Test splitting text by token count."""
        counter = TokenCounter()
        text = "First sentence. Second sentence. Third sentence. Fourth sentence."
        chunks = counter.split_by_tokens(text, chunk_size=10)
        
        assert len(chunks) > 0
        assert all(isinstance(chunk, str) for chunk in chunks)
        
        # Each chunk should be roughly within token limit
        for chunk in chunks:
            if counter.count_tokens(chunk) > 15:  # Allow some flexibility
                pytest.fail(f"Chunk too large: {counter.count_tokens(chunk)} tokens")

    def test_split_empty_text(self):
        """Test splitting empty text."""
        counter = TokenCounter()
        chunks = counter.split_by_tokens("", chunk_size=100)
        assert chunks == []

    def test_simple_tokenizer(self):
        """Test simple whitespace tokenizer."""
        counter = TokenCounter(tokenizer_type=TokenizerType.SIMPLE)
        count = counter.count_tokens("one two three four five")
        assert count == 5  # Simple tokenizer counts words


class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_get_tokenizer(self):
        """Test get_tokenizer factory function."""
        tokenizer1 = get_tokenizer("gpt-3.5-turbo")
        tokenizer2 = get_tokenizer("gpt-3.5-turbo")
        
        # Should return same instance (cached)
        assert tokenizer1 is tokenizer2

    def test_count_tokens_function(self):
        """Test quick count_tokens function."""
        count = count_tokens("Hello, world!")
        assert count > 0
        assert isinstance(count, int)

    def test_count_tokens_different_models(self):
        """Test counting with different models."""
        text = "This is a test."
        count1 = count_tokens(text, model_name="gpt-3.5-turbo")
        count2 = count_tokens(text, model_name="gpt-4")
        
        # Counts might be the same or different depending on encoding
        assert count1 > 0
        assert count2 > 0
