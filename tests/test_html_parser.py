"""Tests for HTML parser."""

import pytest
from pathlib import Path
from chunking.parsers.web import HTMLParser
from chunking.core.models import ElementType


@pytest.fixture
def html_parser():
    """Provide an HTML parser instance."""
    return HTMLParser()


@pytest.fixture
def sample_html_path():
    """Provide path to sample HTML file."""
    return "tests/fixtures/sample.html"


class TestHTMLParser:
    """Tests for HTMLParser class."""

    def test_create_parser(self, html_parser):
        """Test creating an HTML parser."""
        assert html_parser is not None

    def test_supports_format(self, html_parser):
        """Test format support detection."""
        assert html_parser.supports_format("test.html") is True
        assert html_parser.supports_format("test.htm") is True
        assert html_parser.supports_format("test.md") is False
        assert html_parser.supports_format("test.txt") is False

    def test_parse_sample_file(self, html_parser, sample_html_path):
        """Test parsing sample HTML file."""
        doc = html_parser.parse(sample_html_path)
        
        assert doc is not None
        assert len(doc.elements) > 0
        assert doc.metadata['filename'] == 'sample.html'
        assert doc.metadata['format'] == 'html'

    def test_parse_headings(self, html_parser, sample_html_path):
        """Test that headings are correctly parsed."""
        doc = html_parser.parse(sample_html_path)
        
        headings = doc.get_headings()
        assert len(headings) > 0
        
        # Check we have different heading levels
        levels = {h.level for h in headings}
        assert 1 in levels
        assert 2 in levels

    def test_parse_paragraphs(self, html_parser, sample_html_path):
        """Test that paragraphs are correctly parsed."""
        doc = html_parser.parse(sample_html_path)
        
        paragraphs = doc.get_paragraphs()
        assert len(paragraphs) > 0
        
        # Check paragraphs have content
        for para in paragraphs:
            assert len(para.text.strip()) > 0

    def test_scripts_removed(self, html_parser, sample_html_path):
        """Test that script content is removed."""
        doc = html_parser.parse(sample_html_path)
        
        # Check that no element contains script content
        for elem in doc.elements:
            assert "console.log" not in elem.text.lower()
            assert "alert" not in elem.text.lower()
            assert "<script>" not in elem.text.lower()

    def test_styles_removed(self, html_parser, sample_html_path):
        """Test that style content is removed."""
        doc = html_parser.parse(sample_html_path)
        
        # Check that no element contains style content
        for elem in doc.elements:
            assert "font-family" not in elem.text.lower()
            assert "<style>" not in elem.text.lower()

    def test_parse_simple_html(self, html_parser, tmp_path):
        """Test parsing simple HTML content."""
        html_file = tmp_path / "simple.html"
        html_file.write_text("""<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
    <h1>Title</h1>
    <p>This is a paragraph.</p>
    <h2>Section</h2>
    <p>Another paragraph here.</p>
</body>
</html>
""")
        
        doc = html_parser.parse(str(html_file))
        
        assert len(doc.elements) == 4
        
        # Check first element is H1
        assert doc.elements[0].type == ElementType.HEADING
        assert doc.elements[0].level == 1
        assert "Title" in doc.elements[0].text
        
        # Check second element is paragraph
        assert doc.elements[1].type == ElementType.PARAGRAPH

    def test_parse_all_heading_levels(self, html_parser, tmp_path):
        """Test parsing all heading levels H1-H6."""
        html_file = tmp_path / "headings.html"
        html_file.write_text("""<html><body>
<h1>H1</h1>
<h2>H2</h2>
<h3>H3</h3>
<h4>H4</h4>
<h5>H5</h5>
<h6>H6</h6>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        headings = doc.get_headings()
        
        assert len(headings) == 6
        levels = [h.level for h in headings]
        assert levels == [1, 2, 3, 4, 5, 6]

    def test_clean_text_extraction(self, html_parser, tmp_path):
        """Test that text is cleanly extracted without HTML tags."""
        html_file = tmp_path / "tags.html"
        html_file.write_text("""<html><body>
<p>This has <strong>bold</strong> and <em>italic</em> text.</p>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        paragraphs = doc.get_paragraphs()
        
        assert len(paragraphs) > 0
        text = paragraphs[0].text
        
        # Check text is clean (no HTML tags)
        assert "<strong>" not in text
        assert "<em>" not in text
        
        # Check content is preserved
        assert "bold" in text
        assert "italic" in text

    def test_parse_lists(self, html_parser, tmp_path):
        """Test parsing HTML lists."""
        html_file = tmp_path / "lists.html"
        html_file.write_text("""<html><body>
<ul>
    <li>Item 1</li>
    <li>Item 2</li>
    <li>Item 3</li>
</ul>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        lists = doc.filter_by_type(ElementType.LIST)
        
        assert len(lists) > 0
        assert "Item 1" in lists[0].text

    def test_parse_code_blocks(self, html_parser, tmp_path):
        """Test parsing code blocks."""
        html_file = tmp_path / "code.html"
        html_file.write_text("""<html><body>
<pre><code>def hello():
    return "world"</code></pre>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        code_blocks = doc.filter_by_type(ElementType.CODE_BLOCK)
        
        assert len(code_blocks) > 0
        assert "def hello" in code_blocks[0].text

    def test_element_positions(self, html_parser, tmp_path):
        """Test that element positions are sequential."""
        html_file = tmp_path / "positions.html"
        html_file.write_text("""<html><body>
<h1>First</h1>
<p>Paragraph 1</p>
<h2>Second</h2>
<p>Paragraph 2</p>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        
        positions = [elem.position for elem in doc.elements]
        assert positions == list(range(len(doc.elements)))

    def test_parse_empty_html(self, html_parser, tmp_path):
        """Test parsing HTML with no content raises validation error."""
        from chunking.core import FileValidationError
        
        html_file = tmp_path / "empty.html"
        html_file.write_text("")
        
        with pytest.raises(FileValidationError, match="File is empty"):
            html_parser.parse(str(html_file))

    def test_parse_nested_elements(self, html_parser, tmp_path):
        """Test parsing nested HTML elements."""
        html_file = tmp_path / "nested.html"
        html_file.write_text("""<html><body>
<div>
    <h1>Title</h1>
    <div>
        <p>Nested paragraph</p>
    </div>
</div>
</body></html>
""")
        
        doc = html_parser.parse(str(html_file))
        
        # Should still find heading and paragraph despite nesting
        headings = doc.get_headings()
        paragraphs = doc.get_paragraphs()
        
        assert len(headings) > 0
        assert len(paragraphs) > 0
