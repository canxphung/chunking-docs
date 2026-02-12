"""Tests for Markdown parser."""

import pytest
from pathlib import Path
from chunking.parsers.web import MarkdownParser
from chunking.core.models import ElementType


@pytest.fixture
def markdown_parser():
    """Provide a markdown parser instance."""
    return MarkdownParser()


@pytest.fixture
def sample_markdown_path():
    """Provide path to sample markdown file."""
    return "tests/fixtures/sample.md"


class TestMarkdownParser:
    """Tests for MarkdownParser class."""

    def test_create_parser(self, markdown_parser):
        """Test creating a markdown parser."""
        assert markdown_parser is not None

    def test_supports_format(self, markdown_parser):
        """Test format support detection."""
        assert markdown_parser.supports_format("test.md") is True
        assert markdown_parser.supports_format("test.markdown") is True
        assert markdown_parser.supports_format("test.html") is False
        assert markdown_parser.supports_format("test.txt") is False

    def test_parse_sample_file(self, markdown_parser, sample_markdown_path):
        """Test parsing sample markdown file."""
        doc = markdown_parser.parse(sample_markdown_path)
        
        assert doc is not None
        assert len(doc.elements) > 0
        assert doc.metadata['filename'] == 'sample.md'
        assert doc.metadata['format'] == 'markdown'

    def test_parse_headings(self, markdown_parser, sample_markdown_path):
        """Test that headings are correctly parsed."""
        doc = markdown_parser.parse(sample_markdown_path)
        
        headings = doc.get_headings()
        assert len(headings) > 0
        
        # Check we have different heading levels
        levels = {h.level for h in headings}
        assert 1 in levels
        assert 2 in levels

    def test_parse_paragraphs(self, markdown_parser, sample_markdown_path):
        """Test that paragraphs are correctly parsed."""
        doc = markdown_parser.parse(sample_markdown_path)
        
        paragraphs = doc.get_paragraphs()
        assert len(paragraphs) > 0
        
        # Check paragraphs have content
        for para in paragraphs:
            assert len(para.text.strip()) > 0

    def test_parse_code_blocks(self, markdown_parser, sample_markdown_path):
        """Test that code blocks are correctly parsed."""
        doc = markdown_parser.parse(sample_markdown_path)
        
        code_blocks = doc.filter_by_type(ElementType.CODE_BLOCK)
        assert len(code_blocks) > 0
        
        # Check code block contains expected content
        code_text = code_blocks[0].text
        assert "def hello_world" in code_text

    def test_parse_simple_markdown(self, markdown_parser, tmp_path):
        """Test parsing simple markdown content."""
        # Create a simple markdown file
        md_file = tmp_path / "simple.md"
        md_file.write_text("""# Title

This is a paragraph.

## Section

Another paragraph here.
""")
        
        doc = markdown_parser.parse(str(md_file))
        
        assert len(doc.elements) == 4
        
        # Check first element is H1
        assert doc.elements[0].type == ElementType.HEADING
        assert doc.elements[0].level == 1
        assert doc.elements[0].text == "Title"
        
        # Check second element is paragraph
        assert doc.elements[1].type == ElementType.PARAGRAPH
        
        # Check third element is H2
        assert doc.elements[2].type == ElementType.HEADING
        assert doc.elements[2].level == 2

    def test_parse_all_heading_levels(self, markdown_parser, tmp_path):
        """Test parsing all heading levels H1-H6."""
        md_file = tmp_path / "headings.md"
        md_file.write_text("""# H1
## H2
### H3
#### H4
##### H5
###### H6
""")
        
        doc = markdown_parser.parse(str(md_file))
        headings = doc.get_headings()
        
        assert len(headings) == 6
        levels = [h.level for h in headings]
        assert levels == [1, 2, 3, 4, 5, 6]

    def test_parse_empty_file(self, markdown_parser, tmp_path):
        """Test parsing empty markdown file raises validation error."""
        from chunking.core import FileValidationError
        
        md_file = tmp_path / "empty.md"
        md_file.write_text("")
        
        with pytest.raises(FileValidationError, match="File is empty"):
            markdown_parser.parse(str(md_file))

    def test_element_positions(self, markdown_parser, tmp_path):
        """Test that element positions are sequential."""
        md_file = tmp_path / "positions.md"
        md_file.write_text("""# First

Paragraph 1

## Second

Paragraph 2
""")
        
        doc = markdown_parser.parse(str(md_file))
        
        positions = [elem.position for elem in doc.elements]
        assert positions == list(range(len(doc.elements)))

    def test_parse_markdown_with_formatting(self, markdown_parser, tmp_path):
        """Test parsing markdown with bold/italic formatting."""
        md_file = tmp_path / "formatted.md"
        md_file.write_text("""# Title

This has **bold** and *italic* text.
""")
        
        doc = markdown_parser.parse(str(md_file))
        
        # Check that text with formatting is captured
        paragraphs = doc.get_paragraphs()
        assert len(paragraphs) > 0
        # Note: The parser may or may not strip markdown formatting
        assert "bold" in paragraphs[0].text
        assert "italic" in paragraphs[0].text
