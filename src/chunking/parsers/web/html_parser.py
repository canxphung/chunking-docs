"""
HTML parser for converting HTML documents to ParsedDocument.

This parser uses BeautifulSoup to extract document structure from HTML files:
- Headings (<h1> through <h6>)
- Paragraphs (<p>)
- Code blocks (<pre>, <code>)
- Lists (<ul>, <ol>)
- Tables (<table>)
"""

from pathlib import Path
from typing import List, Optional

from bs4 import BeautifulSoup, Tag

from ...core.base import BaseParser
from ...core.config import ParserConfig
from ...core.models import DocumentElement, ElementType, ParsedDocument
from ...utils.text_utils import clean_whitespace


class HTMLParser(BaseParser):
    """
    Parser for HTML (.html, .htm) files.
    
    Uses BeautifulSoup to extract semantic content and structure.
    
    Example:
        >>> parser = HTMLParser()
        >>> doc = parser.parse("index.html")
        >>> print(f"Found {len(doc.get_headings())} headings")
    """

    def __init__(self, config: Optional[ParserConfig] = None):
        """Initialize the HTML parser."""
        super().__init__(config)

    def supports_format(self, file_path: str) -> bool:
        """Check if file is an HTML file."""
        path = Path(file_path)
        return path.suffix.lower() in ['.html', '.htm']

    def parse(self, file_path: str) -> ParsedDocument:
        """
        Parse an HTML file into a ParsedDocument.

        Args:
            file_path: Path to the HTML file

        Returns:
            ParsedDocument with extracted elements

        Raises:
            FileValidationError: If file validation fails
        """
        # Validate file
        self.validate_file(file_path)
        
        # Read file
        path = Path(file_path)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse HTML
        soup = BeautifulSoup(content, 'lxml')
        
        # Remove scripts and styles
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Parse content
        elements = self._parse_soup(soup)
        
        # Create parsed document
        metadata = {
            'filename': path.name,
            'format': 'html',
            'extension': path.suffix,
        }
        
        return ParsedDocument(elements=elements, metadata=metadata)

    def _parse_soup(self, soup: BeautifulSoup) -> List[DocumentElement]:
        """
        Parse BeautifulSoup object into document elements.

        Args:
            soup: BeautifulSoup parsed HTML

        Returns:
            List of DocumentElements
        """
        elements: List[DocumentElement] = []
        position = 0

        # Find body or use entire document
        body = soup.find('body')
        if body is None:
            body = soup

        # Iterate through elements in document order
        for element in body.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'pre', 'code', 'ul', 'ol', 'table']):
            # Skip if this element is inside another element we already processed
            if self._is_nested_in_processed(element):
                continue

            element_type, level = self._classify_element(element)
            
            # Extract clean text
            text = self._extract_text(element)
            
            if not text.strip():
                continue

            # Create document element
            doc_element = DocumentElement(
                type=element_type,
                text=text,
                level=level,
                position=position,
                metadata={}
            )
            
            elements.append(doc_element)
            position += 1

        return elements

    def _classify_element(self, element: Tag) -> tuple[ElementType, Optional[int]]:
        """
        Classify an HTML element and determine its heading level if applicable.

        Args:
            element: BeautifulSoup Tag element

        Returns:
            Tuple of (ElementType, heading_level)
        """
        tag_name = element.name.lower()

        # Heading tags
        if tag_name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            level = int(tag_name[1])
            return (ElementType.HEADING, level)

        # Paragraph
        elif tag_name == 'p':
            return (ElementType.PARAGRAPH, None)

        # Code blocks
        elif tag_name in ['pre', 'code']:
            return (ElementType.CODE_BLOCK, None)

        # Lists
        elif tag_name in ['ul', 'ol']:
            return (ElementType.LIST, None)

        # Tables
        elif tag_name == 'table':
            if self.config.extract_tables:
                return (ElementType.TABLE, None)
            else:
                return (ElementType.OTHER, None)

        # Other
        else:
            return (ElementType.OTHER, None)

    def _extract_text(self, element: Tag) -> str:
        """
        Extract clean text from an HTML element.

        Args:
            element: BeautifulSoup Tag element

        Returns:
            Cleaned text content
        """
        # Get text
        text = element.get_text(separator=' ', strip=True)
        
        # Clean whitespace
        text = clean_whitespace(text, preserve_paragraphs=False)
        
        return text

    def _is_nested_in_processed(self, element: Tag) -> bool:
        """
        Check if element is nested inside another element we care about.
        
        This prevents double-processing of nested elements.

        Args:
            element: BeautifulSoup Tag element

        Returns:
            True if nested, False otherwise
        """
        # For now, we just check if it's inside a paragraph or pre tag
        # More sophisticated logic could be added if needed
        parent = element.parent
        
        # Check parents
        while parent:
            if parent.name in ['p', 'pre', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                # This element is nested inside a processed element
                if parent != element:
                    return True
            parent = parent.parent

        return False
