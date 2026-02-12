"""
Sentence-based chunking strategy.

This chunker groups sentences together, never splitting mid-sentence,
to create more natural chunks.
"""

from typing import List, Optional, Dict, Any

from ..core.base import BaseChunker
from ..core.config import ChunkingConfig
from ..core.models import ParsedDocument, Chunk, ChunkingResult
from ..utils.tokenizers import get_tokenizer
from ..utils.text_utils import split_sentences


class SentenceBasedChunker(BaseChunker):
    """
    Chunker that groups sentences, never splitting mid-sentence.
    
    This strategy is better for maintaining semantic coherence,
    especially for question-answering tasks where sentence boundaries
    are important.
    
    Example:
        >>> config = ChunkingConfig(chunk_size=256, overlap_size=25)
        >>> chunker = SentenceBasedChunker(config)
        >>> result = chunker.chunk(parsed_doc)
    """

    def __init__(self, config: Optional[ChunkingConfig] = None):
        """Initialize the chunker."""
        super().__init__(config)
        self.tokenizer = get_tokenizer(self.config.model_name)

    def chunk(self, document: ParsedDocument) -> ChunkingResult:
        """
        Chunk a parsed document using sentence-based strategy.

        Args:
            document: ParsedDocument to chunk

        Returns:
            ChunkingResult with chunks and statistics
        """
        if not document.elements:
            return ChunkingResult(chunks=[], statistics={})

        # Combine all text
        full_text = "\n\n".join(elem.text for elem in document.elements)
        
        # Split into sentences
        sentences = split_sentences(full_text)
        
        # Group sentences into chunks
        chunks = self._group_sentences(sentences, document.metadata)
        
        return ChunkingResult(chunks=chunks, statistics={})

    def _group_sentences(
        self,
        sentences: List[str],
        doc_metadata: Dict[str, Any]
    ) -> List[Chunk]:
        """
        Group sentences into chunks.
        
        Args:
            sentences: List of sentences
            doc_metadata: Document metadata
        
        Returns:
            List of chunks
        """
        chunks = []
        current_sentences = []
        current_tokens = 0
        overlap_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_tokens = self.tokenizer.count_tokens(sentence)
            
            # Check if adding this sentence would exceed limit
            if current_tokens + sentence_tokens > self.config.chunk_size and current_sentences:
                # Create chunk from current sentences
                chunk_text = " ".join(current_sentences)
                chunk = Chunk(
                    text=chunk_text,
                    token_count=current_tokens,
                    metadata={
                        'source_file': doc_metadata.get('filename', ''),
                        'chunk_index': len(chunks),
                        'num_sentences': len(current_sentences),
                        'chunking_strategy': 'sentence_based',
                    }
                )
                chunks.append(chunk)
                
                # Calculate overlap in sentences
                if self.config.overlap_size > 0:
                    overlap_sentences = []
                    overlap_tokens = 0
                    
                    for s in reversed(current_sentences):
                        s_tokens = self.tokenizer.count_tokens(s)
                        if overlap_tokens + s_tokens > self.config.overlap_size:
                            break
                        overlap_sentences.insert(0, s)
                        overlap_tokens += s_tokens
                    
                    current_sentences = overlap_sentences[:]
                    current_tokens = overlap_tokens
                else:
                    current_sentences = []
                    current_tokens = 0
            
            # Add sentence to current chunk
            current_sentences.append(sentence)
            current_tokens += sentence_tokens
        
        # Add remaining sentences as final chunk
        if current_sentences:
            chunk_text = " ".join(current_sentences)
            chunk = Chunk(
                text=chunk_text,
                token_count=self.tokenizer.count_tokens(chunk_text),
                metadata={
                    'source_file': doc_metadata.get('filename', ''),
                    'chunk_index': len(chunks),
                    'num_sentences': len(current_sentences),
                    'chunking_strategy': 'sentence_based',
                }
            )
            chunks.append(chunk)
        
        return chunks
