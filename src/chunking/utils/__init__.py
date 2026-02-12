"""Utility modules for the chunking system."""

from .logger import ContextLogger, get_logger, setup_logging
from .text_utils import (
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
from .tokenizers import TokenCounter, count_tokens, get_tokenizer
from .validators import (
    ConfigValidationError,
    FileValidationError,
    validate_config,
    validate_config_values,
    validate_file_exists,
    validate_file_format,
    validate_file_size,
    validate_non_empty_string,
    validate_positive_integer,
)

__all__ = [
    # Tokenizers
    "TokenCounter",
    "get_tokenizer",
    "count_tokens",
    # Text utils
    "clean_whitespace",
    "normalize_unicode",
    "split_sentences",
    "detect_paragraphs",
    "remove_page_artifacts",
    "truncate_text",
    "extract_text_preview",
    "count_words",
    "is_likely_content",
    # Validators
    "FileValidationError",
    "ConfigValidationError",
    "validate_file_exists",
    "validate_file_format",
    "validate_file_size",
    "validate_config",
    "validate_config_values",
    "validate_positive_integer",
    "validate_non_empty_string",
    # Logger
    "get_logger",
    "setup_logging",
    "ContextLogger",
]
