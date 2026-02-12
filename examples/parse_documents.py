"""
Example script demonstrating document parser usage.

This script shows how to:
1. Use the parser factory to auto-detect formats
2. Parse Markdown and HTML documents
3. Access parsed document elements
"""

from chunking.parsers import get_default_factory
from chunking.core.models import ElementType


def print_separator(title: str):
    """Print a formatted separator."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def demonstrate_parser_factory():
    """Demonstrate using the parser factory."""
    print_separator("Parser Factory Demo")
    
    factory = get_default_factory()
    
    # List supported formats
    print("\nSupported formats:")
    for fmt in factory.list_supported_formats():
        print(f"  - {fmt}")
    
    # Check if formats are supported
    print("\nFormat support checks:")
    print(f"  Markdown (.md): {factory.supports_format('test.md')}")
    print(f"  HTML (.html): {factory.supports_format('test.html')}")
    print(f"  PDF (.pdf): {factory.supports_format('test.pdf')}")


def parse_markdown_example():
    """Demonstrate parsing a Markdown file."""
    print_separator("Markdown Parser Demo")
    
    factory = get_default_factory()
    
    try:
        # Get parser and parse file
        parser = factory.get_parser("tests/fixtures/sample.md")
        doc = parser.parse("tests/fixtures/sample.md")
        
        print(f"\nParsed: {doc.metadata['filename']}")
        print(f"Format: {doc.metadata['format']}")
        print(f"Total elements: {len(doc.elements)}")
        
        # Count element types
        headings = doc.get_headings()
        paragraphs = doc.get_paragraphs()
        code_blocks = doc.filter_by_type(ElementType.CODE_BLOCK)
        
        print(f"\nElement breakdown:")
        print(f"  - Headings: {len(headings)}")
        print(f"  - Paragraphs: {len(paragraphs)}")
        print(f"  - Code blocks: {len(code_blocks)}")
        
        # Show headings
        print(f"\nHeadings found:")
        for heading in headings[:5]:  # Show first 5
            indent = "  " * heading.level
            print(f"{indent}H{heading.level}: {heading.text}")
        
        # Show first paragraph
        if paragraphs:
            print(f"\nFirst paragraph preview:")
            preview = paragraphs[0].text[:100] + "..." if len(paragraphs[0].text) > 100 else paragraphs[0].text
            print(f"  {preview}")
        
        # Show code block if exists
        if code_blocks:
            print(f"\nCode block found:")
            code_preview = code_blocks[0].text[:150]
            print(f"  {code_preview}...")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def parse_html_example():
    """Demonstrate parsing an HTML file."""
    print_separator("HTML Parser Demo")
    
    factory = get_default_factory()
    
    try:
        # Get parser and parse file
        parser = factory.get_parser("tests/fixtures/sample.html")
        doc = parser.parse("tests/fixtures/sample.html")
        
        print(f"\nParsed: {doc.metadata['filename']}")
        print(f"Format: {doc.metadata['format']}")
        print(f"Total elements: {len(doc.elements)}")
        
        # Count element types
        headings = doc.get_headings()
        paragraphs = doc.get_paragraphs()
        lists = doc.filter_by_type(ElementType.LIST)
        code_blocks = doc.filter_by_type(ElementType.CODE_BLOCK)
        
        print(f"\nElement breakdown:")
        print(f"  - Headings: {len(headings)}")
        print(f"  - Paragraphs: {len(paragraphs)}")
        print(f"  - Lists: {len(lists)}")
        print(f"  - Code blocks: {len(code_blocks)}")
        
        # Show headings
        print(f"\nHeadings found:")
        for heading in headings[:5]:  # Show first 5
            indent = "  " * heading.level
            print(f"{indent}H{heading.level}: {heading.text}")
        
        # Verify scripts/styles are removed
        print(f"\nSecurity check:")
        has_script = any("console.log" in elem.text.lower() or "alert" in elem.text.lower() 
                        for elem in doc.elements)
        has_style = any("font-family" in elem.text.lower() for elem in doc.elements)
        
        print(f"  Scripts removed: {'✓' if not has_script else '✗'}")
        print(f"  Styles removed: {'✓' if not has_style else '✗'}")
        
    except FileNotFoundError:
        print("\n⚠️  Sample file not found. Run from project root directory.")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def compare_formats():
    """Compare parsing the same content in different formats."""
    print_separator("Format Comparison")
    
    factory = get_default_factory()
    
    files = [
        "tests/fixtures/sample.md",
        "tests/fixtures/sample.html",
    ]
    
    print("\nComparing document structure across formats:\n")
    
    for file_path in files:
        try:
            parser = factory.get_parser(file_path)
            doc = parser.parse(file_path)
            
            headings = len(doc.get_headings())
            paragraphs = len(doc.get_paragraphs())
            
            print(f"{doc.metadata['format'].upper():8s} | Headings: {headings:2d} | Paragraphs: {paragraphs:2d}")
        
        except Exception as e:
            print(f"  Error parsing {file_path}: {e}")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 60)
    print("  Academic Document Chunking - Parser Demonstration")
    print("=" * 60)
    
    demonstrate_parser_factory()
    parse_markdown_example()
    parse_html_example()
    compare_formats()
    
    print("\n" + "=" * 60)
    print("  ✓ All demonstrations completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
