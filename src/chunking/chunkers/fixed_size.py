"""
Fixed-size chunking strategy.

This chunker creates chunks of approximately equal size based on token count,
without considering document structure.
"""

from typing import List, Optional, Dict, Any

from ..core.base import BaseChunker
from ..core.config import ChunkingConfig
from ..core.models import ParsedDocument, Chunk, ChunkingResult
from ..utils.tokenizers import get_tokenizer


class FixedSizeChunker(BaseChunker):
    """
    Simple chunker that creates fixed-size chunks by token count.
    
    This is a fallback strategy that doesn't consider document structure.
    It simply accumulates text until reaching the chunk size, then starts
    a new chunk.
    
    Example:
        >>> config = ChunkingConfig(chunk_size=512, overlap_size=50)
        >>> chunker = FixedSizeChunker(config)
        >>> result = chunker.chunk(parsed_doc)
    """

    def __init__(self, config: Optional[ChunkingConfig] = None):
        """Initialize the chunker."""
        super().__init__(config)
        self.tokenizer = get_tokenizer(self.config.model_name)

    def chunk(self, document: ParsedDocument) -> ChunkingResult:
        """
        Chunk a parsed document using fixed-size strategy.

        Args:
            document: ParsedDocument to chunk

        Returns:
            ChunkingResult with chunks and statistics
        """
        if not document.elements:
            return ChunkingResult(chunks=[], statistics={})

        # Combine all text
        full_text = "\n\n".join(elem.text for elem in document.elements)
        
        # Split into token-sized chunks
        chunks = self._split_text(full_text, document.metadata)
        
        return ChunkingResult(chunks=chunks, statistics={})

    def _split_text(
        self,
        text: str,
        doc_metadata: Dict[str, Any]
    ) -> List[Chunk]:
        """
        Split text into fixed-size chunks.
        
        Args:
            text: Text to split
            doc_metadata: Document metadata
        
        Returns:
            List of chunks
        """
        chunks = []
        words = text.split()
        
        current_words = []
        current_tokens = 0
        overlap_words = []
        
        for word in words:
            current_words.append(word)
            current_text = " ".join(current_words)
            current_tokens = self.tokenizer.count_tokens(current_text)
            
            if current_tokens >= self.config.chunk_size:
                # Create chunk
                chunk_text = " ".join(current_words)
                chunk = Chunk(
                    text=chunk_text,
                    token_count=current_tokens,
                    metadata={
                        'source_file': doc_metadata.get('filename', ''),
                        'chunk_index': len(chunks),
                        'chunking_strategy': 'fixed_size',
                    }
                )
                chunks.append(chunk)
                
                # Calculate overlap
                if self.config.overlap_size > 0:
                    # Take last N words for overlap
                    overlap_text = ""
                    overlap_words = []
                    
                    for w in reversed(current_words):
                        test_overlap = " ".join([w] + overlap_words)
                        if self.tokenizer.count_tokens(test_overlap) > self.config.overlap_size:
                            break
                        overlap_words.insert(0, w)
                    
                    current_words = overlap_words[:]
                    current_tokens = self.tokenizer.count_tokens(" ".join(current_words))
                else:
                    current_words = []
                    current_tokens = 0
        
        # Add remaining words as final chunk
        if current_words:
            chunk_text = " ".join(current_words)
            chunk = Chunk(
                text=chunk_text,
                token_count=self.tokenizer.count_tokens(chunk_text),
                metadata={
                    'source_file': doc_metadata.get('filename', ''),
                    'chunk_index': len(chunks),
                    'chunking_strategy': 'fixed_size',
                }
            )
            chunks.append(chunk)
        
        return chunks
