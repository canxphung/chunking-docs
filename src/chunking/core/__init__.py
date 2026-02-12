"""Core package for academic document chunking."""

from .base import BaseChunker, BaseParser, BaseProcessor, ChunkingError, FileValidationError
from .config import ChunkingConfig, ParserConfig
from .models import (
    Chunk,
    ChunkingResult,
    DocumentElement,
    ElementType,
    ParsedDocument,
)

__all__ = [
    # Models
    "ElementType",
    "DocumentElement",
    "ParsedDocument",
    "Chunk",
    "ChunkingResult",
    # Config
    "ChunkingConfig",
    "ParserConfig",
    # Base classes
    "BaseParser",
    "BaseChunker",
    "BaseProcessor",
    # Exceptions
    "ChunkingError",
    "FileValidationError",
]
