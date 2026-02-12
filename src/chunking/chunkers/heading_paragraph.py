"""
Heading + Paragraph chunking strategy.

This chunker groups paragraphs under their parent headings, maintaining document
structure and context while respecting chunk size limits.
"""

from typing import List, Optional, Dict, Any
from copy import deepcopy

from ..core.base import BaseChunker, ChunkingError
from ..core.config import ChunkingConfig
from ..core.models import (
    ParsedDocument,
    DocumentElement,
    ElementType,
    Chunk,
    ChunkingResult,
)
from ..utils.tokenizers import get_tokenizer
from ..utils.text_utils import split_sentences


class HeadingParagraphChunker(BaseChunker):
    """
    Chunker that groups paragraphs under headings.
    
    This strategy:
    1. Maintains heading hierarchy for context
    2. Groups paragraphs under their parent headings
    3. Splits at natural boundaries when size limit reached
    4. Includes heading context in chunk metadata
    5. Adds overlap between chunks if configured
    
    Example:
        >>> config = ChunkingConfig(chunk_size=512, overlap_size=50)
        >>> chunker = HeadingParagraphChunker(config)
        >>> result = chunker.chunk(parsed_doc)
        >>> print(f"Created {len(result.chunks)} chunks")
    """

    def __init__(self, config: Optional[ChunkingConfig] = None):
        """Initialize the chunker."""
        super().__init__(config)
        self.tokenizer = get_tokenizer(self.config.model_name)

    def chunk(self, document: ParsedDocument) -> ChunkingResult:
        """
        Chunk a parsed document using heading+paragraph strategy.

        Args:
            document: ParsedDocument to chunk

        Returns:
            ChunkingResult with chunks and statistics

        Raises:
            ChunkingError: If chunking fails
        """
        if not document.elements:
            # Return empty result for empty document
            return ChunkingResult(chunks=[], statistics={})

        chunks: List[Chunk] = []
        
        # Track current state
        current_elements: List[DocumentElement] = []
        current_token_count = 0
        heading_stack: List[DocumentElement] = []  # Stack of current headings
        
        for element in document.elements:
            if element.type == ElementType.HEADING:
                # Update heading stack based on level
                self._update_heading_stack(heading_stack, element)
                
                # Check if we should start a new chunk
                element_tokens = self.tokenizer.count_tokens(element.text)
                
                if current_elements and self._should_start_new_chunk(
                    current_token_count, element_tokens, is_heading=True
                ):
                    # Finalize current chunk
                    chunk = self._create_chunk(
                        current_elements,
                        heading_stack[:-1] if heading_stack else [],  # Exclude the new heading
                        document.metadata
                    )
                    chunks.append(chunk)
                    
                    # Start new chunk with overlap
                    current_elements = self._get_overlap_elements(current_elements)
                    current_token_count = sum(
                        self.tokenizer.count_tokens(e.text) for e in current_elements
                    )
                
                # Add heading to current chunk
                current_elements.append(element)
                current_token_count += element_tokens
            
            elif element.type in [ElementType.PARAGRAPH, ElementType.CODE_BLOCK, ElementType.LIST]:
                element_tokens = self.tokenizer.count_tokens(element.text)
                
                # Check if adding this element would exceed limit
                if current_elements and (current_token_count + element_tokens > self.config.chunk_size):
                    # Check if element itself is oversized
                    if element_tokens > self.config.chunk_size:
                        # Finalize current chunk first
                        if current_elements:
                            chunk = self._create_chunk(
                                current_elements, heading_stack, document.metadata
                            )
                            chunks.append(chunk)
                        
                        # Split oversized element
                        split_chunks = self._split_oversized_element(
                            element, heading_stack, document.metadata
                        )
                        chunks.extend(split_chunks)
                        
                        # Start fresh
                        current_elements = []
                        current_token_count = 0
                    else:
                        # Finalize current chunk
                        chunk = self._create_chunk(
                            current_elements, heading_stack, document.metadata
                        )
                        chunks.append(chunk)
                        
                        # Start new chunk with overlap and heading context
                        overlap_elements = self._get_overlap_elements(current_elements)
                        current_elements = self._get_heading_context(heading_stack) + overlap_elements
                        current_token_count = sum(
                            self.tokenizer.count_tokens(e.text) for e in current_elements
                        )
                        
                        # Add the new element
                        current_elements.append(element)
                        current_token_count += element_tokens
                else:
                    # Add element to current chunk
                    current_elements.append(element)
                    current_token_count += element_tokens
        
        # Finalize any remaining elements
        if current_elements:
            chunk = self._create_chunk(current_elements, heading_stack, document.metadata)
            chunks.append(chunk)
        
        return ChunkingResult(chunks=chunks, statistics={})

    def _update_heading_stack(
        self,
        heading_stack: List[DocumentElement],
        new_heading: DocumentElement
    ) -> None:
        """
        Update the heading stack based on new heading level.
        
        Args:
            heading_stack: Current stack of headings
            new_heading: New heading to add
        """
        # Remove headings at same or lower level
        while heading_stack and heading_stack[-1].level >= new_heading.level:
            heading_stack.pop()
        
        # Add new heading
        heading_stack.append(new_heading)

    def _should_start_new_chunk(
        self,
        current_token_count: int,
        new_element_tokens: int,
        is_heading: bool = False
    ) -> bool:
        """
        Determine if we should start a new chunk.
        
        Args:
            current_token_count: Current chunk token count
            new_element_tokens: Tokens in new element
            is_heading: Whether new element is a heading
        
        Returns:
            True if should start new chunk
        """
        # Always start new chunk if we'd exceed max size
        if current_token_count + new_element_tokens > self.config.max_chunk_size:
            return True
        
        # For headings at major levels (H1, H2), prefer starting new chunk
        # if we're above min size
        if is_heading and self.config.preserve_headings:
            if current_token_count >= self.config.min_chunk_size:
                return True
        
        return False

    def _get_overlap_elements(
        self,
        elements: List[DocumentElement]
    ) -> List[DocumentElement]:
        """
        Get overlap elements from previous chunk.
        
        Args:
            elements: Elements from previous chunk
        
        Returns:
            Elements to include as overlap
        """
        if self.config.overlap_size == 0 or not elements:
            return []
        
        # Take elements from the end until we reach overlap size
        overlap_elements = []
        overlap_tokens = 0
        
        for element in reversed(elements):
            element_tokens = self.tokenizer.count_tokens(element.text)
            
            if overlap_tokens + element_tokens > self.config.overlap_size:
                break
            
            overlap_elements.insert(0, deepcopy(element))
            overlap_tokens += element_tokens
        
        return overlap_elements

    def _get_heading_context(
        self,
        heading_stack: List[DocumentElement]
    ) -> List[DocumentElement]:
        """
        Get heading context for new chunk.
        
        Args:
            heading_stack: Current heading stack
        
        Returns:
            Heading elements to include in new chunk
        """
        if not self.config.preserve_headings or not heading_stack:
            return []
        
        # Include all headings in stack
        return [deepcopy(h) for h in heading_stack]

    def _create_chunk(
        self,
        elements: List[DocumentElement],
        heading_stack: List[DocumentElement],
        doc_metadata: Dict[str, Any]
    ) -> Chunk:
        """
        Create a chunk from elements.
        
        Args:
            elements: Elements to include in chunk
            heading_stack: Current heading context
            doc_metadata: Document metadata
        
        Returns:
            Chunk object
        """
        # Combine element texts
        texts = [elem.text for elem in elements]
        
        # Optionally prepend heading path
        if self.config.include_heading_path and heading_stack:
            heading_path_text = " > ".join(h.text for h in heading_stack)
            texts.insert(0, f"[{heading_path_text}]")
        
        chunk_text = "\n\n".join(texts)
        
        # Count tokens
        token_count = self.tokenizer.count_tokens(chunk_text)
        
        # Build metadata
        metadata: Dict[str, Any] = {
            'source_file': doc_metadata.get('filename', ''),
            'num_elements': len(elements),
        }
        
        # Add heading information
        if heading_stack:
            metadata['heading_path'] = [h.text for h in heading_stack]
            metadata['heading_levels'] = [h.level for h in heading_stack]
            metadata['section'] = heading_stack[-1].text if heading_stack else None
        
        # Add position information
        if elements:
            metadata['start_position'] = elements[0].position
            metadata['end_position'] = elements[-1].position
        
        # Add element type breakdown
        type_counts = {}
        for elem in elements:
            type_name = elem.type.value
            type_counts[type_name] = type_counts.get(type_name, 0) + 1
        metadata['element_types'] = type_counts
        
        return Chunk(
            text=chunk_text,
            metadata=metadata,
            token_count=token_count
        )

    def _split_oversized_element(
        self,
        element: DocumentElement,
        heading_stack: List[DocumentElement],
        doc_metadata: Dict[str, Any]
    ) -> List[Chunk]:
        """
        Split an oversized element into multiple chunks.
        
        Args:
            element: Oversized element
            heading_stack: Current heading context
            doc_metadata: Document metadata
        
        Returns:
            List of chunks from split element
        """
        chunks = []
        
        # Try splitting by sentences first
        sentences = split_sentences(element.text)
        
        if len(sentences) > 1:
            # Group sentences into chunks
            current_sentences = []
            current_tokens = 0
            
            for sentence in sentences:
                sentence_tokens = self.tokenizer.count_tokens(sentence)
                
                if current_tokens + sentence_tokens > self.config.chunk_size:
                    if current_sentences:
                        # Create chunk from current sentences
                        chunk_text = " ".join(current_sentences)
                        chunk = self._create_simple_chunk(
                            chunk_text, heading_stack, doc_metadata, is_split=True
                        )
                        chunks.append(chunk)
                    
                    current_sentences = [sentence]
                    current_tokens = sentence_tokens
                else:
                    current_sentences.append(sentence)
                    current_tokens += sentence_tokens
            
            # Add remaining sentences
            if current_sentences:
                chunk_text = " ".join(current_sentences)
                chunk = self._create_simple_chunk(
                    chunk_text, heading_stack, doc_metadata, is_split=True
                )
                chunks.append(chunk)
        else:
            # Can't split by sentences, split by tokens
            tokens = element.text.split()
            current_chunk_tokens = []
            
            for token in tokens:
                current_chunk_tokens.append(token)
                current_text = " ".join(current_chunk_tokens)
                
                if self.tokenizer.count_tokens(current_text) >= self.config.chunk_size:
                    chunk = self._create_simple_chunk(
                        current_text, heading_stack, doc_metadata, is_split=True
                    )
                    chunks.append(chunk)
                    current_chunk_tokens = []
            
            # Add remaining tokens
            if current_chunk_tokens:
                chunk_text = " ".join(current_chunk_tokens)
                chunk = self._create_simple_chunk(
                    chunk_text, heading_stack, doc_metadata, is_split=True
                )
                chunks.append(chunk)
        
        return chunks

    def _create_simple_chunk(
        self,
        text: str,
        heading_stack: List[DocumentElement],
        doc_metadata: Dict[str, Any],
        is_split: bool = False
    ) -> Chunk:
        """
        Create a simple chunk from text.
        
        Args:
            text: Chunk text
            heading_stack: Current heading context
            doc_metadata: Document metadata
            is_split: Whether this is from a split element
        
        Returns:
            Chunk object
        """
        token_count = self.tokenizer.count_tokens(text)
        
        metadata: Dict[str, Any] = {
            'source_file': doc_metadata.get('filename', ''),
        }
        
        if heading_stack:
            metadata['heading_path'] = [h.text for h in heading_stack]
            metadata['section'] = heading_stack[-1].text
        
        if is_split:
            metadata['is_split_element'] = True
        
        return Chunk(text=text, metadata=metadata, token_count=token_count)
