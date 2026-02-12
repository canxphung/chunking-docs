"""Tests for core data models."""

import pytest
from chunking.core.models import (
    Chunk,
    ChunkingResult,
    DocumentElement,
    ElementType,
    ParsedDocument,
)


class TestElementType:
    """Tests for ElementType enum."""

    def test_element_types_exist(self):
        """Test that all element types are defined."""
        assert ElementType.HEADING.value == "heading"
        assert ElementType.PARAGRAPH.value == "paragraph"
        assert ElementType.TABLE.value == "table"
        assert ElementType.LIST.value == "list"
        assert ElementType.CODE_BLOCK.value == "code_block"
        assert ElementType.IMAGE.value == "image"
        assert ElementType.OTHER.value == "other"


class TestDocumentElement:
    """Tests for DocumentElement dataclass."""

    def test_create_heading(self, sample_heading):
        """Test creating a heading element."""
        assert sample_heading.type == ElementType.HEADING
        assert sample_heading.text == "Introduction"
        assert sample_heading.level == 1
        assert sample_heading.position == 0

    def test_create_paragraph(self, sample_paragraph):
        """Test creating a paragraph element."""
        assert sample_paragraph.type == ElementType.PARAGRAPH
        assert isinstance(sample_paragraph.text, str)
        assert sample_paragraph.level is None

    def test_heading_level_validation(self):
        """Test that heading level is validated."""
        with pytest.raises(ValueError, match="Heading level must be between 1 and 6"):
            DocumentElement(
                type=ElementType.HEADING,
                text="Invalid",
                level=10,
                position=0,
            )

    def test_heading_default_level(self):
        """Test that heading gets default level if not specified."""
        elem = DocumentElement(
            type=ElementType.HEADING,
            text="Title",
            position=0,
        )
        assert elem.level == 1

    def test_to_dict(self, sample_heading):
        """Test serialization to dictionary."""
        data = sample_heading.to_dict()
        assert data["type"] == "heading"
        assert data["text"] == "Introduction"
        assert data["level"] == 1
        assert data["position"] == 0
        assert "metadata" in data

    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "type": "paragraph",
            "text": "Test paragraph",
            "position": 5,
            "level": None,
            "metadata": {"page": 2},
        }
        elem = DocumentElement.from_dict(data)
        assert elem.type == ElementType.PARAGRAPH
        assert elem.text == "Test paragraph"
        assert elem.position == 5
        assert elem.metadata["page"] == 2

    def test_str_representation(self, sample_heading):
        """Test string representation."""
        string = str(sample_heading)
        assert "heading" in string
        assert "L1" in string
        assert "Introduction" in string


class TestParsedDocument:
    """Tests for ParsedDocument dataclass."""

    def test_create_document(self, sample_document):
        """Test creating a parsed document."""
        assert len(sample_document.elements) == 2
        assert sample_document.metadata["filename"] == "test.pdf"

    def test_get_headings(self, multi_section_document):
        """Test filtering headings."""
        headings = multi_section_document.get_headings()
        assert len(headings) == 3
        assert all(h.type == ElementType.HEADING for h in headings)

    def test_get_paragraphs(self, multi_section_document):
        """Test filtering paragraphs."""
        paragraphs = multi_section_document.get_paragraphs()
        assert len(paragraphs) == 3
        assert all(p.type == ElementType.PARAGRAPH for p in paragraphs)

    def test_filter_by_type(self, multi_section_document):
        """Test filtering by element type."""
        headings = multi_section_document.filter_by_type(ElementType.HEADING)
        assert len(headings) == 3

    def test_len(self, sample_document):
        """Test document length."""
        assert len(sample_document) == 2

    def test_to_dict(self, sample_document):
        """Test serialization."""
        data = sample_document.to_dict()
        assert "elements" in data
        assert "metadata" in data
        assert len(data["elements"]) == 2

    def test_from_dict(self):
        """Test deserialization."""
        data = {
            "elements": [
                {
                    "type": "heading",
                    "text": "Title",
                    "position": 0,
                    "level": 1,
                    "metadata": {},
                }
            ],
            "metadata": {"filename": "test.pdf"},
        }
        doc = ParsedDocument.from_dict(data)
        assert len(doc.elements) == 1
        assert doc.metadata["filename"] == "test.pdf"


class TestChunk:
    """Tests for Chunk dataclass."""

    def test_create_chunk(self):
        """Test creating a chunk."""
        chunk = Chunk(
            text="Sample chunk text",
            metadata={"heading_path": "Intro > Background"},
            token_count=10,
        )
        assert chunk.text == "Sample chunk text"
        assert chunk.token_count == 10
        assert chunk.embedding is None

    def test_validate_success(self):
        """Test successful validation."""
        chunk = Chunk(text="Valid chunk", token_count=5)
        assert chunk.validate() is True

    def test_validate_empty_text(self):
        """Test validation fails for empty text."""
        chunk = Chunk(text="", token_count=0)
        with pytest.raises(ValueError, match="Chunk text cannot be empty"):
            chunk.validate()

    def test_validate_negative_tokens(self):
        """Test validation fails for negative token count."""
        chunk = Chunk(text="Test", token_count=-1)
        with pytest.raises(ValueError, match="Token count must be non-negative"):
            chunk.validate()

    def test_validate_invalid_embedding(self):
        """Test validation fails for invalid embedding."""
        chunk = Chunk(text="Test", token_count=5, embedding="not a list")
        with pytest.raises(ValueError, match="Embedding must be a list"):
            chunk.validate()

    def test_len(self):
        """Test chunk length returns token count."""
        chunk = Chunk(text="Test", token_count=42)
        assert len(chunk) == 42

    def test_to_dict(self):
        """Test serialization."""
        chunk = Chunk(text="Test", metadata={"page": 1}, token_count=5)
        data = chunk.to_dict()
        assert data["text"] == "Test"
        assert data["token_count"] == 5

    def test_from_dict(self):
        """Test deserialization."""
        data = {
            "text": "Test chunk",
            "metadata": {"page": 1},
            "token_count": 10,
            "embedding": [0.1, 0.2, 0.3],
        }
        chunk = Chunk.from_dict(data)
        assert chunk.text == "Test chunk"
        assert chunk.token_count == 10
        assert len(chunk.embedding) == 3


class TestChunkingResult:
    """Tests for ChunkingResult dataclass."""

    def test_create_result(self):
        """Test creating a chunking result."""
        chunks = [
            Chunk(text="Chunk 1", token_count=10),
            Chunk(text="Chunk 2", token_count=15),
            Chunk(text="Chunk 3", token_count=20),
        ]
        result = ChunkingResult(chunks=chunks)
        assert len(result.chunks) == 3

    def test_statistics_computed(self):
        """Test that statistics are computed automatically."""
        chunks = [
            Chunk(text="Chunk 1", token_count=10),
            Chunk(text="Chunk 2", token_count=20),
            Chunk(text="Chunk 3", token_count=30),
        ]
        result = ChunkingResult(chunks=chunks)
        
        assert result.statistics["total_chunks"] == 3
        assert result.statistics["total_tokens"] == 60
        assert result.statistics["avg_tokens"] == 20
        assert result.statistics["min_tokens"] == 10
        assert result.statistics["max_tokens"] == 30

    def test_empty_result(self):
        """Test result with no chunks."""
        result = ChunkingResult(chunks=[])
        assert result.statistics["total_chunks"] == 0
        assert result.statistics["total_tokens"] == 0

    def test_filter(self):
        """Test filtering chunks."""
        chunks = [
            Chunk(text="Short", token_count=5),
            Chunk(text="Medium", token_count=15),
            Chunk(text="Long", token_count=25),
        ]
        result = ChunkingResult(chunks=chunks)
        
        # Filter chunks with > 10 tokens
        filtered = result.filter(lambda c: c.token_count > 10)
        assert len(filtered.chunks) == 2

    def test_iteration(self):
        """Test iterating over chunks."""
        chunks = [Chunk(text=f"Chunk {i}", token_count=10) for i in range(3)]
        result = ChunkingResult(chunks=chunks)
        
        count = 0
        for chunk in result:
            count += 1
            assert isinstance(chunk, Chunk)
        assert count == 3

    def test_len(self):
        """Test result length."""
        chunks = [Chunk(text=f"Chunk {i}", token_count=10) for i in range(5)]
        result = ChunkingResult(chunks=chunks)
        assert len(result) == 5
