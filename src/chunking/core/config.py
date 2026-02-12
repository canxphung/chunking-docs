"""
Configuration classes for the chunking system.

This module provides configuration classes for controlling chunking behavior and parsing options:
- ChunkingConfig: Configuration for chunking strategy and parameters
- ParserConfig: Configuration for document parsing
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional, Union

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


@dataclass
class ChunkingConfig:
    """
    Configuration for chunking behavior.

    Attributes:
        chunk_size: Target chunk size in tokens
        min_chunk_size: Minimum allowed chunk size in tokens
        max_chunk_size: Maximum allowed chunk size in tokens
        overlap_size: Number of tokens to overlap between chunks
        preserve_headings: Whether to preserve heading context in chunks
        preserve_tables: Whether to handle tables specially
        include_heading_path: Whether to include heading hierarchy in metadata
        include_page_numbers: Whether to include page numbers in metadata
    """

    chunk_size: int = 512
    min_chunk_size: int = 100
    max_chunk_size: int = 1024
    overlap_size: int = 50
    model_name: str = "gpt-3.5-turbo"  # Model for token counting
    preserve_headings: bool = True
    preserve_tables: bool = True
    include_heading_path: bool = True
    include_page_numbers: bool = True

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        self.validate()

    def validate(self) -> None:
        """
        Validate the configuration parameters.

        Raises:
            ValueError: If any parameter is invalid
        """
        if self.chunk_size <= 0:
            raise ValueError(f"chunk_size must be positive, got {self.chunk_size}")

        if self.min_chunk_size <= 0:
            raise ValueError(f"min_chunk_size must be positive, got {self.min_chunk_size}")

        if self.max_chunk_size <= 0:
            raise ValueError(f"max_chunk_size must be positive, got {self.max_chunk_size}")

        if self.min_chunk_size > self.max_chunk_size:
            raise ValueError(
                f"min_chunk_size ({self.min_chunk_size}) cannot be greater than "
                f"max_chunk_size ({self.max_chunk_size})"
            )

        if self.chunk_size < self.min_chunk_size or self.chunk_size > self.max_chunk_size:
            raise ValueError(
                f"chunk_size ({self.chunk_size}) must be between min_chunk_size "
                f"({self.min_chunk_size}) and max_chunk_size ({self.max_chunk_size})"
            )

        if self.overlap_size < 0:
            raise ValueError(f"overlap_size must be non-negative, got {self.overlap_size}")

        if self.overlap_size >= self.chunk_size:
            raise ValueError(
                f"overlap_size ({self.overlap_size}) must be less than "
                f"chunk_size ({self.chunk_size})"
            )

    def to_dict(self) -> Dict[str, Any]:
        """Convert the config to a dictionary."""
        return {
            "chunk_size": self.chunk_size,
            "min_chunk_size": self.min_chunk_size,
            "max_chunk_size": self.max_chunk_size,
            "overlap_size": self.overlap_size,
            "model_name": self.model_name,
            "preserve_headings": self.preserve_headings,
            "preserve_tables": self.preserve_tables,
            "include_heading_path": self.include_heading_path,
            "include_page_numbers": self.include_page_numbers,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChunkingConfig":
        """
        Create a ChunkingConfig from a dictionary.

        Args:
            data: Dictionary with configuration parameters

        Returns:
            ChunkingConfig instance
        """
        return cls(**data)

    @classmethod
    def from_yaml(cls, yaml_path: Union[str, Path]) -> "ChunkingConfig":
        """
        Load configuration from a YAML file.

        Args:
            yaml_path: Path to YAML configuration file

        Returns:
            ChunkingConfig instance

        Raises:
            ImportError: If PyYAML is not installed
            FileNotFoundError: If the file doesn't exist
        """
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required to load YAML configs. Install with: pip install pyyaml")

        yaml_path = Path(yaml_path)
        if not yaml_path.exists():
            raise FileNotFoundError(f"Config file not found: {yaml_path}")

        with open(yaml_path, "r") as f:
            data = yaml.safe_load(f)

        # Extract chunking config if it's nested
        chunking_data = data.get("chunking", data)
        return cls.from_dict(chunking_data)

    def __str__(self) -> str:
        """String representation of the config."""
        return (
            f"ChunkingConfig(chunk_size={self.chunk_size}, "
            f"overlap={self.overlap_size}, preserve_headings={self.preserve_headings})"
        )


@dataclass
class ParserConfig:
    """
    Configuration for document parsing.

    Attributes:
        ocr_enabled: Enable OCR for scanned documents
        layout_detection: Enable layout detection
        extract_tables: Extract table content
        extract_images: Extract image descriptions/captions
        format_specific: Parser-specific settings (nested dict)
    """

    ocr_enabled: bool = False
    layout_detection: bool = True
    extract_tables: bool = True
    extract_images: bool = False
    format_specific: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        self.validate()

    def validate(self) -> None:
        """
        Validate the configuration parameters.

        Raises:
            ValueError: If any parameter is invalid
        """
        # Ensure format_specific is a dict
        if not isinstance(self.format_specific, dict):
            raise ValueError("format_specific must be a dictionary")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the config to a dictionary."""
        return {
            "ocr_enabled": self.ocr_enabled,
            "layout_detection": self.layout_detection,
            "extract_tables": self.extract_tables,
            "extract_images": self.extract_images,
            "format_specific": self.format_specific,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ParserConfig":
        """
        Create a ParserConfig from a dictionary.

        Args:
            data: Dictionary with configuration parameters

        Returns:
            ParserConfig instance
        """
        return cls(**data)

    @classmethod
    def from_yaml(cls, yaml_path: Union[str, Path]) -> "ParserConfig":
        """
        Load configuration from a YAML file.

        Args:
            yaml_path: Path to YAML configuration file

        Returns:
            ParserConfig instance

        Raises:
            ImportError: If PyYAML is not installed
            FileNotFoundError: If the file doesn't exist
        """
        if not YAML_AVAILABLE:
            raise ImportError("PyYAML is required to load YAML configs. Install with: pip install pyyaml")

        yaml_path = Path(yaml_path)
        if not yaml_path.exists():
            raise FileNotFoundError(f"Config file not found: {yaml_path}")

        with open(yaml_path, "r") as f:
            data = yaml.safe_load(f)

        # Extract parser config if it's nested
        parser_data = data.get("parser", data)
        return cls.from_dict(parser_data)

    def __str__(self) -> str:
        """String representation of the config."""
        return (
            f"ParserConfig(ocr={self.ocr_enabled}, "
            f"tables={self.extract_tables}, images={self.extract_images})"
        )
