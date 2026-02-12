"""
Example script demonstrating document chunking.

This script shows how to:
1. Parse documents (from Phase 2)
2. Chunk them using different strategies (Phase 3)
3. Analyze chunking results
"""

from chunking.parsers import get_default_factory as get_parser_factory
from chunking.chunkers import (
    HeadingParagraphChunker,
    FixedSizeChunker,
    SentenceBasedChunker,
)
from chunking.core import ChunkingConfig


def print_separator(title: str):
    """Print a formatted separator."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demonstrate_heading_paragraph_chunking():
    """Demonstrate heading+paragraph chunking."""
    print_separator("Heading + Paragraph Chunking")
    
    try:
        # Parse a markdown file
        parser_factory = get_parser_factory()
        parser = parser_factory.get_parser("tests/fixtures/sample.md")
        doc = parser.parse("tests/fixtures/sample.md")
        
        print(f"\nParsed document: {doc.metadata['filename']}")
        print(f"Total elements: {len(doc.elements)}")
        print(f"Headings: {len(doc.get_headings())}")
        print(f"Paragraphs: {len(doc.get_paragraphs())}")
        
        # Configure chunking
        config = ChunkingConfig(
            chunk_size=256,
            overlap_size=30,
            preserve_headings=True,
            include_heading_path=True
        )
        
        # Chunk the document
        chunker = HeadingParagraphChunker(config)
        result = chunker.chunk(doc)
        
        print(f"\nChunking Results:")
        print(f"  Total chunks: {len(result.chunks)}")
        print(f"  Average chunk size: {result.statistics.get('average_chunk_size', 'N/A'):.0f} tokens")
        
        # Show first few chunks
        print(f"\nFirst 3 chunks:")
        for i, chunk in enumerate(result.chunks[:3]):
            print(f"\n  Chunk {i+1}:")
            print(f"    Tokens: {chunk.token_count}")
            print(f"    Heading: {chunk.metadata.get('heading_path', 'N/A')}")
            print(f"    Elements: {chunk.metadata.get('num_elements', 'N/A')}")
            preview = chunk.text[:150].replace('\n', ' ')
            print(f"    Preview: {preview}...")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def demonstrate_fixed_size_chunking():
    """Demonstrate fixed-size chunking."""
    print_separator("Fixed-Size Chunking")
    
    try:
        # Parse document
        parser_factory = get_parser_factory()
        parser = parser_factory.get_parser("tests/fixtures/sample.md")
        doc = parser.parse("tests/fixtures/sample.md")
        
        # Configure chunking
        config = ChunkingConfig(
            chunk_size=200,
            overlap_size=20,
        )
        
        # Chunk the document
        chunker = FixedSizeChunker(config)
        result = chunker.chunk(doc)
        
        print(f"\nChunking Results:")
        print(f"  Total chunks: {len(result.chunks)}")
        
        # Show chunk size distribution
        print(f"\n  Chunk Sizes:")
        for i, chunk in enumerate(result.chunks[:5]):
            print(f"    Chunk {i+1}: {chunk.token_count} tokens")
        
        if len(result.chunks) > 5:
            print(f"    ... and {len(result.chunks) - 5} more chunks")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def demonstrate_sentence_based_chunking():
    """Demonstrate sentence-based chunking."""
    print_separator("Sentence-Based Chunking")
    
    try:
        # Parse document
        parser_factory = get_parser_factory()
        parser = parser_factory.get_parser("tests/fixtures/sample.md")
        doc = parser.parse("tests/fixtures/sample.md")
        
        # Configure chunking
        config = ChunkingConfig(
            chunk_size=150,
            overlap_size=15,
        )
        
        # Chunk the document
        chunker = SentenceBasedChunker(config)
        result = chunker.chunk(doc)
        
        print(f"\nChunking Results:")
        print(f"  Total chunks: {len(result.chunks)}")
        
        # Show sentence counts
        print(f"\n  Sentences per Chunk:")
        for i, chunk in enumerate(result.chunks[:5]):
            num_sentences = chunk.metadata.get('num_sentences', 'N/A')
            print(f"    Chunk {i+1}: {num_sentences} sentences ({chunk.token_count} tokens)")
        
        if len(result.chunks) > 5:
            print(f"    ... and {len(result.chunks) - 5} more chunks")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def compare_strategies():
    """Compare different chunking strategies."""
    print_separator("Comparing Chunking Strategies")
    
    try:
        # Parse document
        parser_factory = get_parser_factory()
        parser = parser_factory.get_parser("tests/fixtures/sample.md")
        doc = parser.parse("tests/fixtures/sample.md")
        
        # Same config for all
        config = ChunkingConfig(chunk_size=200, overlap_size=20)
        
        strategies = [
            ("Heading+Paragraph", HeadingParagraphChunker(config)),
            ("Fixed-Size", FixedSizeChunker(config)),
            ("Sentence-Based", SentenceBasedChunker(config)),
        ]
        
        print(f"\nDocument: {doc.metadata['filename']}")
        print(f"Config: {config.chunk_size} tokens/chunk, {config.overlap_size} overlap")
        print(f"\nResults:\n")
        
        print(f"{'Strategy':<20} {'Chunks':>10} {'Avg Size':>12}")
        print("-" * 45)
        
        for name, chunker in strategies:
            result = chunker.chunk(doc)
            avg_size = sum(c.token_count for c in result.chunks) / len(result.chunks) if result.chunks else 0
            print(f"{name:<20} {len(result.chunks):>10} {avg_size:>12.0f}")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("  Academic Document Chunking - Phase 3 Demonstration")
    print("=" * 70)
    
    demonstrate_heading_paragraph_chunking()
    demonstrate_fixed_size_chunking()
    demonstrate_sentence_based_chunking()
    compare_strategies()
    
    print("\n" + "=" * 70)
    print("  ✓ All demonstrations completed!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
