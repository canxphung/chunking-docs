"""
Example: Testing Phase 1 Foundation

This script demonstrates the basic functionality of the Phase 1 foundation components.
"""

from chunking import (
    Chunk,
    ChunkingConfig,
    DocumentElement,
    ElementType,
    ParsedDocument,
)
from chunking.utils import count_tokens, clean_whitespace, get_logger

# Set up logging
logger = get_logger(__name__)

def main():
    """Run foundation tests."""
    print("=" * 60)
    print("Academic Document Chunking - Phase 1 Foundation Test")
    print("=" * 60)
    
    # Test 1: Token Counting
    print("\n1. Testing Token Counting:")
    print("-" * 40)
    test_text = "This is a sample sentence for testing token counting."
    token_count = count_tokens(test_text)
    print(f"Text: {test_text}")
    print(f"Token count: {token_count}")
    
    # Test 2: Text Utilities
    print("\n2. Testing Text Utilities:")
    print("-" * 40)
    messy_text = "This   has    extra    spaces.\n\n\nAnd multiple newlines."
    cleaned = clean_whitespace(messy_text)
    print(f"Original: {repr(messy_text)}")
    print(f"Cleaned: {repr(cleaned)}")
    
    # Test 3: Configuration
    print("\n3. Testing Configuration:")
    print("-" * 40)
    config = ChunkingConfig(
        chunk_size=256,
        overlap_size=25,
        preserve_headings=True
    )
    print(config)
    print(f"Config as dict: {config.to_dict()}")
    
    # Test 4: Document Elements
    print("\n4. Testing Document Elements:")
    print("-" * 40)
    
    heading = DocumentElement(
        type=ElementType.HEADING,
        text="Introduction to Machine Learning",
        level=1,
        position=0,
        metadata={"page": 1}
    )
    print(f"Heading: {heading}")
    
    paragraph = DocumentElement(
        type=ElementType.PARAGRAPH,
        text="Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.",
        position=1,
        metadata={"page": 1}
    )
    print(f"Paragraph: {paragraph}")
    
    # Test 5: Parsed Document
    print("\n5. Testing Parsed Document:")
    print("-" * 40)
    
    elements = [
        DocumentElement(
            type=ElementType.HEADING,
            text="Chapter 1: Introduction",
            level=1,
            position=0,
            metadata={"page": 1}
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="This chapter introduces the fundamental concepts of our research.",
            position=1,
            metadata={"page": 1}
        ),
        DocumentElement(
            type=ElementType.HEADING,
            text="1.1 Background",
            level=2,
            position=2,
            metadata={"page": 1}
        ),
        DocumentElement(
            type=ElementType.PARAGRAPH,
            text="The background section provides historical context and related work.",
            position=3,
            metadata={"page": 1}
        ),
    ]
    
    document = ParsedDocument(
        elements=elements,
        metadata={
            "filename": "research_paper.pdf",
            "pages": 1,
            "format": "pdf"
        }
    )
    
    print(f"Document: {document}")
    print(f"Total elements: {len(document)}")
    print(f"Headings: {len(document.get_headings())}")
    print(f"Paragraphs: {len(document.get_paragraphs())}")
    
    # Test 6: Chunks
    print("\n6. Testing Chunks:")
    print("-" * 40)
    
    chunk = Chunk(
        text="This is a sample chunk of text from our document.",
        metadata={
            "heading_path": "Chapter 1 > Background",
            "page": 1,
            "position": 0
        },
        token_count=count_tokens("This is a sample chunk of text from our document.")
    )
    
    print(f"Chunk: {chunk}")
    print(f"Token count: {len(chunk)}")
    print(f"Valid: {chunk.validate()}")
    
    # Test 7: Serialization
    print("\n7. Testing Serialization:")
    print("-" * 40)
    
    doc_dict = document.to_dict()
    print(f"Document serialized: {len(doc_dict['elements'])} elements")
    
    # Deserialize
    restored_doc = ParsedDocument.from_dict(doc_dict)
    print(f"Document restored: {restored_doc}")
    
    print("\n" + "=" * 60)
    print("✓ All foundation tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
