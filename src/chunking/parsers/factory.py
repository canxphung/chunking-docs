"""
Parser factory for auto-detecting and selecting appropriate parsers.

This module provides a factory pattern for managing document parsers:
- Automatic format detection by file extension
- Parser registration system
- Fallback mechanisms
"""

from pathlib import Path
from typing import Dict, List, Optional, Type

from ..core.base import BaseParser, FileValidationError
from ..core.config import ParserConfig


class ParserNotFoundError(Exception):
    """Raised when no parser is found for a file format."""
    pass


class ParserFactory:
    """
    Factory for creating and managing document parsers.
    
    The factory automatically selects the appropriate parser based on file extension
    and maintains a registry of available parsers.
    
    Example:
        >>> factory = ParserFactory()
        >>> parser = factory.get_parser("document.md")
        >>> doc = parser.parse("document.md")
    """

    def __init__(self):
        """Initialize the parser factory with an empty registry."""
        self._parsers: Dict[str, Type[BaseParser]] = {}

    def register_parser(
        self,
        extensions: List[str],
        parser_class: Type[BaseParser]
    ) -> None:
        """
        Register a parser for one or more file extensions.

        Args:
            extensions: List of file extensions (e.g., ['.md', '.markdown'])
            parser_class: Parser class to use for these extensions

        Example:
            >>> factory.register_parser(['.md', '.markdown'], MarkdownParser)
        """
        for ext in extensions:
            # Ensure extension starts with dot
            if not ext.startswith('.'):
                ext = f'.{ext}'
            
            # Normalize to lowercase
            ext = ext.lower()
            
            self._parsers[ext] = parser_class

    def get_parser(
        self,
        file_path: str,
        config: Optional[ParserConfig] = None
    ) -> BaseParser:
        """
        Get an appropriate parser for a file.

        Args:
            file_path: Path to the file to parse
            config: Optional parser configuration

        Returns:
            Parser instance configured for the file format

        Raises:
            ParserNotFoundError: If no parser is registered for this format
            FileValidationError: If file doesn't exist or is invalid
        """
        # Get file extension
        path = Path(file_path)
        extension = path.suffix.lower()

        if not extension:
            raise FileValidationError(f"File has no extension: {file_path}")

        # Find parser for extension
        if extension not in self._parsers:
            supported = ', '.join(self._parsers.keys())
            raise ParserNotFoundError(
                f"No parser found for extension '{extension}'. "
                f"Supported formats: {supported}"
            )

        # Create parser instance
        parser_class = self._parsers[extension]
        parser = parser_class(config=config)

        return parser

    def supports_format(self, file_path: str) -> bool:
        """
        Check if a file format is supported.

        Args:
            file_path: Path to check

        Returns:
            True if format is supported, False otherwise
        """
        try:
            path = Path(file_path)
            extension = path.suffix.lower()
            return extension in self._parsers
        except Exception:
            return False

    def list_supported_formats(self) -> List[str]:
        """
        List all supported file formats.

        Returns:
            List of supported file extensions
        """
        return sorted(self._parsers.keys())

    def __str__(self) -> str:
        """String representation of the factory."""
        formats = ', '.join(self.list_supported_formats())
        return f"ParserFactory(formats={formats})"


# Global factory instance
_default_factory: Optional[ParserFactory] = None


def get_default_factory() -> ParserFactory:
    """
    Get the default parser factory instance.
    
    This factory is pre-configured with all available parsers.
    
    Returns:
        Configured ParserFactory instance
    """
    global _default_factory
    
    if _default_factory is None:
        _default_factory = ParserFactory()
        
        # Register available parsers
        try:
            from .web.markdown_parser import MarkdownParser
            _default_factory.register_parser(['.md', '.markdown'], MarkdownParser)
        except ImportError:
            pass
        
        try:
            from .web.html_parser import HTMLParser
            _default_factory.register_parser(['.html', '.htm'], HTMLParser)
        except ImportError:
            pass
    
    return _default_factory
