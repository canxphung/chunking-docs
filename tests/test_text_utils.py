"""Tests for text utilities."""

import pytest
from chunking.utils.text_utils import (
    clean_whitespace,
    count_words,
    detect_paragraphs,
    extract_text_preview,
    is_likely_content,
    normalize_unicode,
    remove_page_artifacts,
    split_sentences,
    truncate_text,
)


class TestCleanWhitespace:
    """Tests for clean_whitespace function."""

    def test_remove_extra_spaces(self):
        """Test removing extra spaces."""
        text = "This  is   a    test"
        result = clean_whitespace(text)
        assert result == "This is a test"

    def test_preserve_paragraphs(self):
        """Test preserving paragraph breaks."""
        text = "Paragraph 1.\n\nParagraph 2."
        result = clean_whitespace(text, preserve_paragraphs=True)
        assert "\n\n" in result

    def test_no_preserve_paragraphs(self):
        """Test not preserving paragraphs."""
        text = "Line 1\nLine 2\n\nLine 3"
        result = clean_whitespace(text, preserve_paragraphs=False)
        assert "\n" not in result

    def test_empty_text(self):
        """Test with empty text."""
        assert clean_whitespace("") == ""


class TestNormalizeUnicode:
    """Tests for normalize_unicode function."""

    def test_normalize_basic(self):
        """Test basic unicode normalization."""
        text = "café"
        result = normalize_unicode(text)
        assert isinstance(result, str)
        assert "caf" in result

    def test_empty_text(self):
        """Test with empty text."""
        assert normalize_unicode("") == ""


class TestSplitSentences:
    """Tests for split_sentences function."""

    def test_split_basic(self):
        """Test basic sentence splitting."""
        text = "First sentence. Second sentence. Third sentence."
        sentences = split_sentences(text)
        assert len(sentences) == 3
        assert "First sentence" in sentences[0]

    def test_multiple_punctuation(self):
        """Test with different punctuation."""
        text = "Question? Statement. Exclamation!"
        sentences = split_sentences(text)
        assert len(sentences) >= 1

    def test_empty_text(self):
        """Test with empty text."""
        assert split_sentences("") == []


class TestDetectParagraphs:
    """Tests for detect_paragraphs function."""

    def test_detect_basic(self):
        """Test basic paragraph detection."""
        text = "Paragraph 1.\n\nParagraph 2.\n\nParagraph 3."
        paragraphs = detect_paragraphs(text)
        assert len(paragraphs) == 3

    def test_single_paragraph(self):
        """Test with single paragraph."""
        text = "This is a single paragraph with no breaks."
        paragraphs = detect_paragraphs(text)
        assert len(paragraphs) == 1

    def test_empty_text(self):
        """Test with empty text."""
        assert detect_paragraphs("") == []


class TestRemovePageArtifacts:
    """Tests for remove_page_artifacts function."""

    def test_remove_page_numbers(self):
        """Test removing page numbers."""
        text = "Page content\n42\nMore content"
        result = remove_page_artifacts(text)
        assert "42" not in result.split("\n")

    def test_remove_page_prefix(self):
        """Test removing 'Page N' patterns."""
        text = "Content\nPage 5\nMore content"
        result = remove_page_artifacts(text)
        assert "Page 5" not in result

    def test_preserve_content(self):
        """Test that actual content is preserved."""
        text = "This is important content that should stay."
        result = remove_page_artifacts(text)
        assert "important content" in result


class TestTruncateText:
    """Tests for truncate_text function."""

    def test_truncate_long_text(self):
        """Test truncating long text."""
        text = "A" * 100
        result = truncate_text(text, max_length=20)
        assert len(result) == 20
        assert result.endswith("...")

    def test_short_text_unchanged(self):
        """Test that short text is not truncated."""
        text = "Short"
        result = truncate_text(text, max_length=20)
        assert result == text

    def test_custom_suffix(self):
        """Test custom suffix."""
        text = "A" * 100
        result = truncate_text(text, max_length=20, suffix="[...]")
        assert result.endswith("[...]")


class TestExtractTextPreview:
    """Tests for extract_text_preview function."""

    def test_preview_long_text(self):
        """Test preview of long text."""
        text = "A" * 200
        preview = extract_text_preview(text, max_chars=50)
        assert len(preview) == 50

    def test_preview_short_text(self):
        """Test preview of short text."""
        text = "Short text"
        preview = extract_text_preview(text, max_chars=100)
        assert preview == text


class TestCountWords:
    """Tests for count_words function."""

    def test_count_basic(self):
        """Test basic word counting."""
        assert count_words("one two three") == 3

    def test_count_empty(self):
        """Test counting empty text."""
        assert count_words("") == 0

    def test_count_with_punctuation(self):
        """Test counting with punctuation."""
        count = count_words("Hello, world! How are you?")
        assert count > 0


class TestIsLikelyContent:
    """Tests for is_likely_content function."""

    def test_sufficient_words(self):
        """Test text with sufficient words."""
        text = "This is a meaningful piece of content with enough words."
        assert is_likely_content(text, min_words=5) is True

    def test_insufficient_words(self):
        """Test text with too few words."""
        text = "Too short"
        assert is_likely_content(text, min_words=5) is False

    def test_empty_text(self):
        """Test empty text."""
        assert is_likely_content("", min_words=1) is False

    def test_whitespace_only(self):
        """Test whitespace-only text."""
        assert is_likely_content("   ", min_words=1) is False
