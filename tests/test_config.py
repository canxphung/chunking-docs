"""Tests for configuration classes."""

import tempfile
from pathlib import Path

import pytest
from chunking.core.config import ChunkingConfig, ParserConfig


class TestChunkingConfig:
    """Tests for ChunkingConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = ChunkingConfig()
        assert config.chunk_size == 512
        assert config.min_chunk_size == 100
        assert config.max_chunk_size == 1024
        assert config.overlap_size == 50
        assert config.preserve_headings is True

    def test_custom_config(self):
        """Test custom configuration."""
        config = ChunkingConfig(
            chunk_size=256,
            overlap_size=25,
            preserve_headings=False,
        )
        assert config.chunk_size == 256
        assert config.overlap_size == 25
        assert config.preserve_headings is False

    def test_validation_negative_chunk_size(self):
        """Test validation fails for negative chunk size."""
        with pytest.raises(ValueError, match="chunk_size must be positive"):
            ChunkingConfig(chunk_size=-1)

    def test_validation_min_max_relationship(self):
        """Test validation of min/max relationship."""
        with pytest.raises(ValueError, match="min_chunk_size.*cannot be greater than"):
            ChunkingConfig(min_chunk_size=100, max_chunk_size=50)

    def test_validation_chunk_size_bounds(self):
        """Test chunk size is within min/max bounds."""
        with pytest.raises(ValueError, match="chunk_size.*must be between"):
            ChunkingConfig(chunk_size=2000, min_chunk_size=100, max_chunk_size=1000)

    def test_validation_overlap_too_large(self):
        """Test overlap cannot be >= chunk size."""
        with pytest.raises(ValueError, match="overlap_size.*must be less than"):
            ChunkingConfig(chunk_size=100, overlap_size=100)

    def test_to_dict(self, sample_config):
        """Test serialization to dictionary."""
        data = sample_config.to_dict()
        assert data["chunk_size"] == 512
        assert data["overlap_size"] == 50
        assert "preserve_headings" in data

    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "chunk_size": 256,
            "min_chunk_size": 50,
            "max_chunk_size": 512,
            "overlap_size": 25,
            "preserve_headings": False,
            "preserve_tables": True,
            "include_heading_path": True,
            "include_page_numbers": False,
        }
        config = ChunkingConfig.from_dict(data)
        assert config.chunk_size == 256
        assert config.overlap_size == 25
        assert config.preserve_headings is False

    def test_from_yaml(self):
        """Test loading from YAML file."""
        yaml_content = """
chunking:
  chunk_size: 384
  overlap_size: 30
  preserve_headings: true
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            temp_path = f.name

        try:
            config = ChunkingConfig.from_yaml(temp_path)
            assert config.chunk_size == 384
            assert config.overlap_size == 30
        finally:
            Path(temp_path).unlink()

    def test_from_yaml_file_not_found(self):
        """Test error when YAML file doesn't exist."""
        with pytest.raises(FileNotFoundError):
            ChunkingConfig.from_yaml("nonexistent.yaml")


class TestParserConfig:
    """Tests for ParserConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = ParserConfig()
        assert config.ocr_enabled is False
        assert config.layout_detection is True
        assert config.extract_tables is True
        assert config.extract_images is False
        assert config.format_specific == {}

    def test_custom_config(self):
        """Test custom configuration."""
        config = ParserConfig(
            ocr_enabled=True,
            extract_images=True,
            format_specific={"pdf": {"strategy": "unstructured"}},
        )
        assert config.ocr_enabled is True
        assert config.extract_images is True
        assert "pdf" in config.format_specific

    def test_validation_format_specific_not_dict(self):
        """Test validation fails if format_specific is not a dict."""
        with pytest.raises(ValueError, match="format_specific must be a dictionary"):
            ParserConfig(format_specific="invalid")

    def test_to_dict(self, sample_parser_config):
        """Test serialization to dictionary."""
        data = sample_parser_config.to_dict()
        assert data["ocr_enabled"] is False
        assert data["layout_detection"] is True
        assert "extract_tables" in data

    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "ocr_enabled": True,
            "layout_detection": False,
            "extract_tables": True,
            "extract_images": True,
            "format_specific": {"pdf": {"ocr_lang": "eng"}},
        }
        config = ParserConfig.from_dict(data)
        assert config.ocr_enabled is True
        assert config.layout_detection is False
        assert config.format_specific["pdf"]["ocr_lang"] == "eng"

    def test_from_yaml(self):
        """Test loading from YAML file."""
        yaml_content = """
parser:
  ocr_enabled: true
  extract_images: true
  format_specific:
    pdf:
      strategy: docling
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            temp_path = f.name

        try:
            config = ParserConfig.from_yaml(temp_path)
            assert config.ocr_enabled is True
            assert config.extract_images is True
            assert config.format_specific["pdf"]["strategy"] == "docling"
        finally:
            Path(temp_path).unlink()
