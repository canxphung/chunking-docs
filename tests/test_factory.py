"""Tests for parser factory."""

import pytest
from chunking.parsers import ParserFactory, ParserNotFoundError, get_default_factory
from chunking.parsers.web import HTMLParser, MarkdownParser
from chunking.core import FileValidationError


class TestParserFactory:
    """Tests for ParserFactory class."""

    def test_create_factory(self):
        """Test creating a parser factory."""
        factory = ParserFactory()
        assert factory is not None
        assert factory.list_supported_formats() == []

    def test_register_parser(self):
        """Test registering a parser."""
        factory = ParserFactory()
        factory.register_parser(['.md', '.markdown'], MarkdownParser)
        
        assert '.md' in factory.list_supported_formats()
        assert '.markdown' in factory.list_supported_formats()

    def test_register_parser_without_dot(self):
        """Test registering parser with extension without dot."""
        factory = ParserFactory()
        factory.register_parser(['md'], MarkdownParser)
        
        assert '.md' in factory.list_supported_formats()

    def test_get_parser_for_markdown(self):
        """Test getting parser for markdown file."""
        factory = ParserFactory()
        factory.register_parser(['.md'], MarkdownParser)
        
        parser = factory.get_parser("test.md")
        assert isinstance(parser, MarkdownParser)

    def test_get_parser_for_html(self):
        """Test getting parser for HTML file."""
        factory = ParserFactory()
        factory.register_parser(['.html'], HTMLParser)
        
        parser = factory.get_parser("test.html")
        assert isinstance(parser, HTMLParser)

    def test_get_parser_unsupported_format(self):
        """Test error when format is not supported."""
        factory = ParserFactory()
        
        with pytest.raises(ParserNotFoundError, match="No parser found"):
            factory.get_parser("test.pdf")

    def test_get_parser_no_extension(self):
        """Test error when file has no extension."""
        factory = ParserFactory()
        
        with pytest.raises(FileValidationError, match="no extension"):
            factory.get_parser("test")

    def test_supports_format(self):
        """Test checking format support."""
        factory = ParserFactory()
        factory.register_parser(['.md'], MarkdownParser)
        
        assert factory.supports_format("test.md") is True
        assert factory.supports_format("test.html") is False

    def test_list_supported_formats(self):
        """Test listing supported formats."""
        factory = ParserFactory()
        factory.register_parser(['.md', '.markdown'], MarkdownParser)
        factory.register_parser(['.html', '.htm'], HTMLParser)
        
        formats = factory.list_supported_formats()
        assert '.md' in formats
        assert '.markdown' in formats
        assert '.html' in formats
        assert '.htm' in formats
        assert len(formats) == 4

    def test_case_insensitive_extension(self):
        """Test that extensions are case-insensitive."""
        factory = ParserFactory()
        factory.register_parser(['.MD'], MarkdownParser)
        
        parser = factory.get_parser("test.md")
        assert isinstance(parser, MarkdownParser)


class TestDefaultFactory:
    """Tests for default factory instance."""

    def test_get_default_factory(self):
        """Test getting default factory."""
        factory = get_default_factory()
        assert factory is not None
        
        # Should have parsers registered
        formats = factory.list_supported_formats()
        assert len(formats) > 0

    def test_default_factory_has_markdown(self):
        """Test default factory has markdown parser."""
        factory = get_default_factory()
        assert factory.supports_format("test.md")

    def test_default_factory_has_html(self):
        """Test default factory has HTML parser."""
        factory = get_default_factory()
        assert factory.supports_format("test.html")

    def test_default_factory_singleton(self):
        """Test default factory is a singleton."""
        factory1 = get_default_factory()
        factory2 = get_default_factory()
        assert factory1 is factory2
