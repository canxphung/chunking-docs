"""
Core data models for the chunking system.

This module defines the fundamental data structures used throughout the chunking pipeline:
- ElementType: Enum for document element classification
- DocumentElement: Represents a single element in a parsed document
- ParsedDocument: Container for a list of document elements
- Chunk: Represents a single chunk of text with metadata
- ChunkingResult: Container for chunking results with statistics
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Iterator, List, Optional


class ElementType(Enum):
    """Types of elements that can be extracted from documents."""

    HEADING = "heading"
    PARAGRAPH = "paragraph"
    TABLE = "table"
    LIST = "list"
    CODE_BLOCK = "code_block"
    IMAGE = "image"
    OTHER = "other"


@dataclass
class DocumentElement:
    """
    Represents a single element in a parsed document.

    Attributes:
        type: Classification of the element (heading, paragraph, etc.)
        text: The textual content of the element
        level: Heading level (1-6) if type is HEADING, None otherwise
        metadata: Additional metadata (page number, position, formatting, etc.)
        position: Sequential position of this element in the document
    """

    type: ElementType
    text: str
    position: int
    level: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate the element after initialization."""
        # Ensure text is a string
        if not isinstance(self.text, str):
            self.text = str(self.text)

        # Validate heading level
        if self.type == ElementType.HEADING:
            if self.level is None:
                self.level = 1  # Default to level 1 if not specified
            elif not (1 <= self.level <= 6):
                raise ValueError(f"Heading level must be between 1 and 6, got {self.level}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the element to a dictionary."""
        return {
            "type": self.type.value,
            "text": self.text,
            "position": self.position,
            "level": self.level,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocumentElement":
        """Create a DocumentElement from a dictionary."""
        return cls(
            type=ElementType(data["type"]),
            text=data["text"],
            position=data["position"],
            level=data.get("level"),
            metadata=data.get("metadata", {}),
        )

    def __str__(self) -> str:
        """String representation of the element."""
        level_str = f" (L{self.level})" if self.level else ""
        preview = self.text[:50] + "..." if len(self.text) > 50 else self.text
        return f"{self.type.value}{level_str}: {preview}"


@dataclass
class ParsedDocument:
    """
    Container for a parsed document with its elements.

    Attributes:
        elements: List of document elements in order
        metadata: Document-level metadata (filename, pages, format, etc.)
    """

    elements: List[DocumentElement]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def get_headings(self) -> List[DocumentElement]:
        """Get all heading elements from the document."""
        return [elem for elem in self.elements if elem.type == ElementType.HEADING]

    def get_paragraphs(self) -> List[DocumentElement]:
        """Get all paragraph elements from the document."""
        return [elem for elem in self.elements if elem.type == ElementType.PARAGRAPH]

    def filter_by_type(self, element_type: ElementType) -> List[DocumentElement]:
        """Filter elements by type."""
        return [elem for elem in self.elements if elem.type == element_type]

    def to_dict(self) -> Dict[str, Any]:
        """Convert the parsed document to a dictionary."""
        return {
            "elements": [elem.to_dict() for elem in self.elements],
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ParsedDocument":
        """Create a ParsedDocument from a dictionary."""
        return cls(
            elements=[DocumentElement.from_dict(elem) for elem in data["elements"]],
            metadata=data.get("metadata", {}),
        )

    def __len__(self) -> int:
        """Return the number of elements in the document."""
        return len(self.elements)

    def __str__(self) -> str:
        """String representation of the document."""
        filename = self.metadata.get("filename", "unknown")
        return f"ParsedDocument({filename}, {len(self.elements)} elements)"


@dataclass
class Chunk:
    """
    Represents a single chunk of text with metadata.

    Attributes:
        text: The chunk content
        metadata: Chunk metadata (heading_path, page_numbers, position, etc.)
        token_count: Number of tokens in the chunk
        embedding: Optional embedding vector for the chunk
    """

    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    token_count: int = 0
    embedding: Optional[List[float]] = None

    def validate(self) -> bool:
        """
        Validate the chunk.

        Returns:
            True if valid, False otherwise

        Raises:
            ValueError: If validation fails with details
        """
        if not self.text or not self.text.strip():
            raise ValueError("Chunk text cannot be empty")
        
        if self.token_count < 0:
            raise ValueError(f"Token count must be non-negative, got {self.token_count}")

        if self.embedding is not None:
            if not isinstance(self.embedding, list):
                raise ValueError("Embedding must be a list of floats")
            if not all(isinstance(x, (int, float)) for x in self.embedding):
                raise ValueError("All embedding values must be numeric")

        return True

    def to_dict(self) -> Dict[str, Any]:
        """Convert the chunk to a dictionary."""
        return {
            "text": self.text,
            "metadata": self.metadata,
            "token_count": self.token_count,
            "embedding": self.embedding,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Chunk":
        """Create a Chunk from a dictionary."""
        return cls(
            text=data["text"],
            metadata=data.get("metadata", {}),
            token_count=data.get("token_count", 0),
            embedding=data.get("embedding"),
        )

    def __len__(self) -> int:
        """Return the token count of the chunk."""
        return self.token_count

    def __str__(self) -> str:
        """String representation of the chunk."""
        preview = self.text[:50] + "..." if len(self.text) > 50 else self.text
        return f"Chunk({self.token_count} tokens): {preview}"


@dataclass
class ChunkingResult:
    """
    Container for chunking results with statistics.

    Attributes:
        chunks: List of generated chunks
        statistics: Statistics about the chunking process
    """

    chunks: List[Chunk]
    statistics: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Compute statistics after initialization if not provided."""
        if not self.statistics:
            self._compute_statistics()

    def _compute_statistics(self) -> None:
        """Compute statistics about the chunks."""
        if not self.chunks:
            self.statistics = {
                "total_chunks": 0,
                "total_tokens": 0,
                "avg_tokens": 0,
                "min_tokens": 0,
                "max_tokens": 0,
            }
            return

        token_counts = [chunk.token_count for chunk in self.chunks]
        self.statistics = {
            "total_chunks": len(self.chunks),
            "total_tokens": sum(token_counts),
            "avg_tokens": sum(token_counts) / len(token_counts),
            "min_tokens": min(token_counts),
            "max_tokens": max(token_counts),
        }

    def filter(self, predicate) -> "ChunkingResult":
        """
        Filter chunks based on a predicate function.

        Args:
            predicate: Function that takes a Chunk and returns bool

        Returns:
            New ChunkingResult with filtered chunks
        """
        filtered_chunks = [chunk for chunk in self.chunks if predicate(chunk)]
        return ChunkingResult(chunks=filtered_chunks)

    def to_dict(self) -> Dict[str, Any]:
        """Convert the chunking result to a dictionary."""
        return {
            "chunks": [chunk.to_dict() for chunk in self.chunks],
            "statistics": self.statistics,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChunkingResult":
        """Create a ChunkingResult from a dictionary."""
        return cls(
            chunks=[Chunk.from_dict(chunk) for chunk in data["chunks"]],
            statistics=data.get("statistics", {}),
        )

    def __iter__(self) -> Iterator[Chunk]:
        """Iterate over the chunks."""
        return iter(self.chunks)

    def __len__(self) -> int:
        """Return the number of chunks."""
        return len(self.chunks)

    def __str__(self) -> str:
        """String representation of the result."""
        stats = self.statistics
        return (
            f"ChunkingResult({stats['total_chunks']} chunks, "
            f"avg {stats['avg_tokens']:.1f} tokens)"
        )
