"""
Markdown parser for converting Markdown documents to ParsedDocument.

This parser uses regex patterns to extract document structure from Markdown files:
- Headings (# through ######)
- Paragraphs
- Code blocks
- Lists
"""

import re
from pathlib import Path
from typing import List, Optional

from ...core.base import BaseParser
from ...core.config import ParserConfig
from ...core.models import DocumentElement, ElementType, ParsedDocument
from ...utils.text_utils import clean_whitespace


class MarkdownParser(BaseParser):
    """
    Parser for Markdown (.md, .markdown) files.
    
    Extracts document structure including headings, paragraphs, code blocks, and lists.
    
    Example:
        >>> parser = MarkdownParser()
        >>> doc = parser.parse("README.md")
        >>> print(f"Found {len(doc.get_headings())} headings")
    """

    def __init__(self, config: Optional[ParserConfig] = None):
        """Initialize the Markdown parser."""
        super().__init__(config)
        
        # Regex patterns
        self.heading_pattern = re.compile(r'^(#{1,6})\s+(.+)$', re.MULTILINE)
        self.code_block_pattern = re.compile(r'```[\w]*\n(.*?)\n```', re.DOTALL)
        self.list_pattern = re.compile(r'^[\s]*[-*+]\s+.+$', re.MULTILINE)

    def supports_format(self, file_path: str) -> bool:
        """Check if file is a Markdown file."""
        path = Path(file_path)
        return path.suffix.lower() in ['.md', '.markdown']

    def parse(self, file_path: str) -> ParsedDocument:
        """
        Parse a Markdown file into a ParsedDocument.

        Args:
            file_path: Path to the Markdown file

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
        
        # Parse content
        elements = self._parse_content(content)
        
        # Create parsed document
        metadata = {
            'filename': path.name,
            'format': 'markdown',
            'extension': path.suffix,
        }
        
        return ParsedDocument(elements=elements, metadata=metadata)

    def _parse_content(self, content: str) -> List[DocumentElement]:
        """
        Parse Markdown content into document elements.

        Args:
            content: Markdown text content

        Returns:
            List of DocumentElements
        """
        elements: List[DocumentElement] = []
        position = 0

        # Strategy: Split content by headings and code blocks, then process sections
        
        # First, extract and mark code blocks to avoid parsing them
        code_blocks = []
        code_placeholder = "<<<CODE_BLOCK_{}>>>"
        
        for i, match in enumerate(self.code_block_pattern.finditer(content)):
            code_blocks.append((match.start(), match.end(), match.group(1)))
            content = content[:match.start()] + code_placeholder.format(i) + content[match.end():]
        
        # Now split by lines and identify structure
        lines = content.split('\n')
        current_paragraph_lines = []
        
        for line_num, line in enumerate(lines):
            # Check if it's a heading
            heading_match = self.heading_pattern.match(line)
            if heading_match:
                # Save any accumulated paragraph
                if current_paragraph_lines:
                    para_text = '\n'.join(current_paragraph_lines)
                    para_text = self._restore_code_blocks(para_text, code_blocks)
                    para_text = clean_whitespace(para_text, preserve_paragraphs=False)
                    if para_text.strip():
                        elements.append(DocumentElement(
                            type=ElementType.PARAGRAPH,
                            text=para_text,
                            position=position,
                            metadata={}
                        ))
                        position += 1
                    current_paragraph_lines = []
                
                # Add heading
                level = len(heading_match.group(1))
                heading_text = heading_match.group(2).strip()
                
                elements.append(DocumentElement(
                    type=ElementType.HEADING,
                    text=heading_text,
                    level=level,
                    position=position,
                    metadata={}
                ))
                position += 1
            
            # Check if it's a code block placeholder
            elif any(code_placeholder.format(i) in line for i in range(len(code_blocks))):
                # Save any accumulated paragraph
                if current_paragraph_lines:
                    para_text = '\n'.join(current_paragraph_lines)
                    para_text = self._restore_code_blocks(para_text, code_blocks)
                    para_text = clean_whitespace(para_text, preserve_paragraphs=False)
                    if para_text.strip():
                        elements.append(DocumentElement(
                            type=ElementType.PARAGRAPH,
                            text=para_text,
                            position=position,
                            metadata={}
                        ))
                        position += 1
                    current_paragraph_lines = []
                
                # Add code block
                for i in range(len(code_blocks)):
                    if code_placeholder.format(i) in line:
                        code_text = code_blocks[i][2]
                        elements.append(DocumentElement(
                            type=ElementType.CODE_BLOCK,
                            text=code_text,
                            position=position,
                            metadata={}
                        ))
                        position += 1
                        break
            
            # Check if it's a list item
            elif self.list_pattern.match(line):
                # For now, add list items to paragraph (we could enhance this later)
                current_paragraph_lines.append(line)
            
            # Empty line - paragraph break
            elif not line.strip():
                if current_paragraph_lines:
                    para_text = '\n'.join(current_paragraph_lines)
                    para_text = self._restore_code_blocks(para_text, code_blocks)
                    para_text = clean_whitespace(para_text, preserve_paragraphs=False)
                    if para_text.strip():
                        elements.append(DocumentElement(
                            type=ElementType.PARAGRAPH,
                            text=para_text,
                            position=position,
                            metadata={}
                        ))
                        position += 1
                    current_paragraph_lines = []
            
            # Regular text line
            else:
                current_paragraph_lines.append(line)
        
        # Save any remaining paragraph
        if current_paragraph_lines:
            para_text = '\n'.join(current_paragraph_lines)
            para_text = self._restore_code_blocks(para_text, code_blocks)
            para_text = clean_whitespace(para_text, preserve_paragraphs=False)
            if para_text.strip():
                elements.append(DocumentElement(
                    type=ElementType.PARAGRAPH,
                    text=para_text,
                    position=position,
                    metadata={}
                ))
        
        return elements

    def _restore_code_blocks(self, text: str, code_blocks: List[tuple]) -> str:
        """Restore code block placeholders with actual content."""
        for i in range(len(code_blocks)):
            placeholder = f"<<<CODE_BLOCK_{i}>>>"
            if placeholder in text:
                text = text.replace(placeholder, code_blocks[i][2])
        return text
