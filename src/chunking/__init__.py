"""
Academic Document Chunking System.

A flexible, maintainable chunking system for academic documents with support
for multiple formats (PDF, DOCX, PPTX, HTML, Markdown).

Example:
    >>> from chunking import ChunkingConfig, DocumentElement, ElementType
    >>> from chunking.utils import count_tokens
    >>> 
    >>> # Count tokens
    >>> tokens = count_tokens("Hello, world!")
    >>> 
    >>> # Create configuration
    >>> config = ChunkingConfig(chunk_size=512, overlap_size=50)
"""

__version__ = "0.1.0"

from .core import (
    BaseChunker,
    BaseParser,
    BaseProcessor,
    Chunk,
    ChunkingConfig,
    ChunkingError,
    ChunkingResult,
    DocumentElement,
    ElementType,
    FileValidationError,
    ParsedDocument,
    ParserConfig,
)

__all__ = [
    # Version
    "__version__",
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
