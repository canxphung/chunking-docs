"""
Abstract base classes for the chunking system.

This module defines the abstract interfaces for parsers, chunkers, and processors:
- BaseParser: Interface for document parsers
- BaseChunker: Interface for chunking strategies
- BaseProcessor: Interface for pre/post processors
"""

import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Optional

from .config import ChunkingConfig, ParserConfig
from .models import ChunkingResult, ParsedDocument


class FileValidationError(Exception):
    """Raised when file validation fails."""
    pass


class ChunkingError(Exception):
    """Base exception for chunking errors."""
    pass


class BaseParser(ABC):
    """
    Abstract base class for document parsers.

    Parsers convert documents in various formats (PDF, DOCX, etc.) into
    a unified ParsedDocument structure.
    """

    def __init__(self, config: Optional[ParserConfig] = None):
        """
        Initialize the parser.

        Args:
            config: Parser configuration (uses defaults if None)
        """
        self.config = config or ParserConfig()

    @abstractmethod
    def parse(self, file_path: str) -> ParsedDocument:
        """
        Parse a document and return a ParsedDocument.

        Args:
            file_path: Path to the document file

        Returns:
            ParsedDocument containing extracted elements

        Raises:
            FileValidationError: If file validation fails
            ChunkingError: If parsing fails
        """
        pass

    @abstractmethod
    def supports_format(self, file_path: str) -> bool:
        """
        Check if this parser supports the given file format.

        Args:
            file_path: Path to the document file

        Returns:
            True if the format is supported, False otherwise
        """
        pass

    def validate_file(self, file_path: str) -> None:
        """
        Validate that the file exists and is accessible.

        Args:
            file_path: Path to the file

        Raises:
            FileValidationError: If validation fails
        """
        path = Path(file_path)

        if not path.exists():
            raise FileValidationError(f"File not found: {file_path}")

        if not path.is_file():
            raise FileValidationError(f"Not a file: {file_path}")

        if path.stat().st_size == 0:
            raise FileValidationError(f"File is empty: {file_path}")

        if not os.access(path, os.R_OK):
            raise FileValidationError(f"File is not readable: {file_path}")

        if not self.supports_format(file_path):
            raise FileValidationError(
                f"Unsupported file format: {path.suffix}. "
                f"Parser {self.__class__.__name__} does not support this format."
            )

    def __str__(self) -> str:
        """String representation of the parser."""
        return f"{self.__class__.__name__}()"


class BaseChunker(ABC):
    """
    Abstract base class for chunking strategies.

    Chunkers take a ParsedDocument and split it into smaller chunks
    according to a specific strategy.
    """

    def __init__(self, config: Optional[ChunkingConfig] = None):
        """
        Initialize the chunker.

        Args:
            config: Chunking configuration (uses defaults if None)
        """
        self.config = config or ChunkingConfig()
        self.validate_config()

    @abstractmethod
    def chunk(self, document: ParsedDocument) -> ChunkingResult:
        """
        Chunk a parsed document.

        Args:
            document: ParsedDocument to chunk

        Returns:
            ChunkingResult containing the chunks and statistics

        Raises:
            ChunkingError: If chunking fails
        """
        pass

    def validate_config(self) -> None:
        """
        Validate the chunking configuration.

        Raises:
            ValueError: If configuration is invalid
        """
        # Config validates itself in __post_init__
        # Subclasses can add additional validation
        pass

    def __str__(self) -> str:
        """String representation of the chunker."""
        return f"{self.__class__.__name__}(chunk_size={self.config.chunk_size})"


class BaseProcessor(ABC):
    """
    Abstract base class for processors.

    Processors can be used for preprocessing (before chunking) or
    postprocessing (after chunking) to transform data.
    """

    @abstractmethod
    def process(self, data: Any) -> Any:
        """
        Process the input data.

        Args:
            data: Input data to process (type depends on processor)

        Returns:
            Processed data (type depends on processor)

        Raises:
            ChunkingError: If processing fails
        """
        pass

    def __str__(self) -> str:
        """String representation of the processor."""
        return f"{self.__class__.__name__}()"
