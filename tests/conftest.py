"""
Test configuration and fixtures for pytest.

This module provides shared fixtures and configuration for all tests.
"""

import pytest
from chunking import ChunkingConfig, DocumentElement, ElementType, ParsedDocument, ParserConfig


@pytest.fixture
def sample_config():
    """Provide a sample chunking configuration."""
    return ChunkingConfig(
        chunk_size=512,
        min_chunk_size=100,
        max_chunk_size=1024,
        overlap_size=50,
        preserve_headings=True,
        preserve_tables=True,
    )


@pytest.fixture
def sample_parser_config():
    """Provide a sample parser configuration."""
    return ParserConfig(
        ocr_enabled=False,
        layout_detection=True,
        extract_tables=True,
        extract_images=False,
    )


@pytest.fixture
def sample_heading():
    """Provide a sample heading element."""
    return DocumentElement(
        type=ElementType.HEADING,
        text="Introduction",
        level=1,
        position=0,
        metadata={"page": 1},
    )


@pytest.fixture
def sample_paragraph():
    """Provide a sample paragraph element."""
    return DocumentElement(
        type=ElementType.PARAGRAPH,
        text="This is a sample paragraph with some content for testing purposes.",
        position=1,
        metadata={"page": 1},
    )


@pytest.fixture
def sample_document(sample_heading, sample_paragraph):
    """Provide a sample parsed document."""
    return ParsedDocument(
        elements=[sample_heading, sample_paragraph],
        metadata={"filename": "test.pdf", "pages": 1, "format": "pdf"},
    )


@pytest.fixture
def multi_section_document():
    """Provide a document with multiple sections and headings."""
    elements = [
        DocumentElement(
            type=ElementType.HEADING,
            text="Chapter 1: Introduction",
            level=1,
            position=0,
            metadata={"page": 1},
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="This is the introduction to our academic paper.",
            position=1,
            metadata={"page": 1},
        ),
        DocumentElement(
            type=ElementType.HEADING,
            text="1.1 Background",
            level=2,
            position=2,
            metadata={"page": 1},
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="The background section provides context for the research.",
            position=3,
            metadata={"page": 1},
        ),
        DocumentElement(
            type=ElementType.HEADING,
            text="Chapter 2: Methodology",
            level=1,
            position=4,
            metadata={"page": 2},
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="Our methodology follows standard research practices.",
            position=5,
            metadata={"page": 2},
        ),
    ]
    
    return ParsedDocument(
        elements=elements,
        metadata={"filename": "paper.pdf", "pages": 2, "format": "pdf"},
    )


@pytest.fixture
def sample_text():
    """Provide sample text for testing."""
    return """
    This is a sample text with multiple sentences. It contains paragraphs
    and various formatting elements. The text is used for testing text
    processing utilities.
    
    This is the second paragraph with more content. We can use this to
    test paragraph detection and other text manipulation functions.
    """
