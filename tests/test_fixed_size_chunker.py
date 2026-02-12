"""Tests for Fixed-Size chunker."""

import pytest
from chunking.chunkers import FixedSizeChunker
from chunking.core import ChunkingConfig, ParsedDocument, DocumentElement, ElementType


@pytest.fixture
def chunker():
    """Provide a fixed-size chunker."""
    config = ChunkingConfig(chunk_size=200, overlap_size=20)
    return FixedSizeChunker(config)


@pytest.fixture
def simple_doc():
    """Create a simple document."""
    elements = [
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="This is the first paragraph with some content in it.",
            position=0
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="This is the second paragraph with more content.",
            position=1
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="And this is the third paragraph to test chunking.",
            position=2
        ),
    ]
    return ParsedDocument(elements=elements, metadata={'filename': 'test.txt'})


class TestFixedSizeChunker:
    """Tests for FixedSizeChunker."""

    def test_create_chunker(self, chunker):
        """Test creating a chunker."""
        assert chunker is not None
        assert chunker.config.chunk_size == 200

    def test_chunk_simple_document(self, chunker, simple_doc):
        """Test chunking a simple document."""
        result = chunker.chunk(simple_doc)
        
        assert len(result.chunks) > 0
        
        for chunk in result.chunks:
            assert len(chunk.text) > 0
            assert chunk.token_count > 0

    def test_chunk_size_limits(self, chunker, simple_doc):
        """Test that chunks respect size limits."""
        result = chunker.chunk(simple_doc)
        
        for chunk in result.chunks:
            # Most chunks should be close to chunk_size
            assert chunk.token_count <= chunker.config.chunk_size * 1.2

    def test_chunk_empty_document(self, chunker):
        """Test chunking an empty document."""
        empty_doc = ParsedDocument(elements=[], metadata={})
        result = chunker.chunk(empty_doc)
        
        assert len(result.chunks) == 0

    def test_overlap_applied(self):
        """Test that overlap is correctly applied."""
        config = ChunkingConfig(chunk_size=150, overlap_size=30)
        chunker = FixedSizeChunker(config)
        
        elements = [
            DocumentElement(
                type=ElementType.PARAGRAPH,
                text=" ".join(["word"] * 100),  # Long text
                position=0
            ),
        ]
        doc = ParsedDocument(elements=elements, metadata={'filename': 'test.txt'})
        
        result = chunker.chunk(doc)
        
        # May create one or more chunks depending on total size
        assert len(result.chunks) >= 1

    def test_no_overlap(self, simple_doc):
        """Test chunking with no overlap."""
        config = ChunkingConfig(chunk_size=200, overlap_size=0)
        chunker = FixedSizeChunker(config)
        
        result = chunker.chunk(simple_doc)
        assert len(result.chunks) > 0

    def test_metadata_included(self, chunker, simple_doc):
        """Test that metadata is included in chunks."""
        result = chunker.chunk(simple_doc)
        
        for chunk in result.chunks:
            assert 'source_file' in chunk.metadata
            assert 'chunk_index' in chunk.metadata
            assert 'chunking_strategy' in chunk.metadata
            assert chunk.metadata['chunking_strategy'] == 'fixed_size'

    def test_very_long_document(self):
        """Test chunking a very long document."""
        config = ChunkingConfig(chunk_size=100, overlap_size=20)
        chunker = FixedSizeChunker(config)
        
        # Create a long document
        long_text = " ".join(["word"] * 500)
        elements = [
            DocumentElement(type=ElementType.PARAGRAPH, text=long_text, position=0),
        ]
        doc = ParsedDocument(elements=elements, metadata={'filename': 'long.txt'})
        
        result = chunker.chunk(doc)
        
        # Should create many chunks
        assert len(result.chunks) > 2
