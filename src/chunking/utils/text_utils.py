"""
Text processing utilities.

This module provides text manipulation and processing functions:
- Whitespace cleaning
- Unicode normalization
- Sentence and paragraph splitting
- Artifact removal (headers, footers, page numbers)
"""

import re
import unicodedata
from typing import List


def clean_whitespace(text: str, preserve_paragraphs: bool = True) -> str:
    """
    Clean extra whitespace from text.

    Args:
        text: Text to clean
        preserve_paragraphs: If True, preserve paragraph breaks (double newlines)

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    # Replace multiple spaces with single space
    text = re.sub(r" +", " ", text)

    # Replace multiple newlines with double newline (paragraph break)
    if preserve_paragraphs:
        # Normalize to unix newlines first
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        # Replace 2+ newlines with exactly 2
        text = re.sub(r"\n\n+", "\n\n", text)
        # Replace single newline + spaces with single space
        text = re.sub(r"\n +", "\n", text)
        text = re.sub(r" +\n", "\n", text)
    else:
        # Replace all newlines with spaces
        text = text.replace("\n", " ")
        text = re.sub(r" +", " ", text)

    return text.strip()


def normalize_unicode(text: str, form: str = "NFKC") -> str:
    """
    Normalize unicode characters.

    Args:
        text: Text to normalize
        form: Unicode normalization form (NFC, NFKC, NFD, NFKD)
              NFKC is recommended for most text processing

    Returns:
        Normalized text
    """
    if not text:
        return ""
    
    return unicodedata.normalize(form, text)


def split_sentences(text: str) -> List[str]:
    """
    Split text into sentences.

    This is a naive implementation using regex. For production use,
    consider using more sophisticated sentence tokenizers like
    spaCy or NLTK.

    Args:
        text: Text to split

    Returns:
        List of sentences
    """
    if not text:
        return []

    # Split on sentence-ending punctuation followed by space and capital letter
    # This is a simple heuristic and won't work perfectly for all cases
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    
    # Clean and filter empty sentences
    sentences = [s.strip() for s in sentences if s.strip()]
    
    return sentences


def detect_paragraphs(text: str) -> List[str]:
    """
    Detect paragraph boundaries in text.

    Paragraphs are detected by double newlines or similar patterns.

    Args:
        text: Text to split into paragraphs

    Returns:
        List of paragraphs
    """
    if not text:
        return []

    # Normalize newlines
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    
    # Split on double newlines
    paragraphs = re.split(r'\n\n+', text)
    
    # Clean and filter empty paragraphs
    paragraphs = [p.strip() for p in paragraphs if p.strip()]
    
    return paragraphs


def remove_page_artifacts(text: str) -> str:
    """
    Remove common page artifacts like headers, footers, page numbers.

    This is a heuristic approach that may need tuning for specific documents.

    Args:
        text: Text to clean

    Returns:
        Text with artifacts removed
    """
    if not text:
        return ""

    lines = text.split("\n")
    cleaned_lines = []

    for line in lines:
        line_stripped = line.strip()
        
        # Skip likely page numbers (single number or "Page N" patterns)
        if re.match(r'^(Page\s+)?\d+$', line_stripped, re.IGNORECASE):
            continue
        
        # Skip very short lines at document boundaries (likely headers/footers)
        # But keep them if they're in the middle of text
        if len(line_stripped) < 3:
            continue
        
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length (including suffix)
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text

    return text[: max_length - len(suffix)] + suffix


def extract_text_preview(text: str, max_chars: int = 100) -> str:
    """
    Extract a preview of text (first N characters).

    Args:
        text: Text to preview
        max_chars: Maximum number of characters

    Returns:
        Text preview
    """
    return truncate_text(text, max_chars)


def count_words(text: str) -> int:
    """
    Count words in text (simple whitespace-based).

    Args:
        text: Text to count words in

    Returns:
        Number of words
    """
    if not text:
        return 0
    return len(text.split())


def is_likely_content(text: str, min_words: int = 5) -> bool:
    """
    Heuristic to determine if text is likely meaningful content.

    Args:
        text: Text to check
        min_words: Minimum number of words to be considered content

    Returns:
        True if likely content, False otherwise
    """
    if not text or not text.strip():
        return False
    
    word_count = count_words(text)
    return word_count >= min_words
