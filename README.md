# Academic Document Chunking System

A flexible, maintainable chunking system for academic documents with support for multiple formats (PDF, DOCX, PPTX, HTML, Markdown).

## 🚀 Features

- **Multiple Format Support**: PDF, DOCX, PPTX, HTML, Markdown (parsers coming in Phase 2)
- **Intelligent Chunking**: Heading + Paragraph Aggregation strategy preserves document structure
- **Configurable**: Flexible configuration for chunk size, overlap, and behavior
- **Extensible**: Clean abstractions for custom parsers, chunkers, and processors
- **Type-Safe**: Full type hints for better IDE support
- **Well-Tested**: Comprehensive test coverage

## 📦 Installation

### Basic Installation (Phase 1 - Foundation)

```bash
# Clone the repository
git clone https://github.com/yourusername/academic-chunking.git
cd academic-chunking

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### With All Dependencies (Future Phases)

```bash
# Install with parser dependencies
pip install -e ".[parsers]"

# Install with all features
pip install -e ".[all]"
```

## 🎯 Quick Start

### Basic Usage

```python
from chunking import ChunkingConfig, ElementType, DocumentElement, ParsedDocument
from chunking.utils import count_tokens

# Count tokens in text
token_count = count_tokens("This is a sample text.")
print(f"Tokens: {token_count}")

# Create configuration
config = ChunkingConfig(
    chunk_size=512,
    overlap_size=50,
    preserve_headings=True
)
print(config)

# Create document elements
heading = DocumentElement(
    type=ElementType.HEADING,
    text="Introduction",
    level=1,
    position=0,
    metadata={"page": 1}
)

paragraph = DocumentElement(
    type=ElementType.PARAGRAPH,
    text="This is the introduction paragraph with important content.",
    position=1,
    metadata={"page": 1}
)

# Create parsed document
document = ParsedDocument(
    elements=[heading, paragraph],
    metadata={"filename": "example.pdf", "pages": 1}
)

print(f"Document: {document}")
print(f"Headings: {len(document.get_headings())}")
print(f"Paragraphs: {len(document.get_paragraphs())}")
```

### Configuration from YAML

```python
from chunking import ChunkingConfig

# Load from YAML file
config = ChunkingConfig.from_yaml("config/default_config.yaml")
print(config)
```

## 📚 Project Structure

```
academic-chunking/
├── src/
│   └── chunking/
│       ├── core/              # Core data models and abstractions
│       │   ├── models.py      # ElementType, DocumentElement, Chunk, etc.
│       │   ├── config.py      # Configuration classes
│       │   └── base.py        # Abstract base classes
│       ├── utils/             # Utilities
│       │   ├── tokenizers.py  # Token counting
│       │   ├── text_utils.py  # Text processing
│       │   ├── validators.py  # Validation functions
│       │   └── logger.py      # Logging setup
│       ├── parsers/           # Document parsers (Phase 2)
│       ├── chunkers/          # Chunking strategies (Phase 3)
│       ├── processors/        # Pre/post processors (Phase 4)
│       └── pipeline/          # Processing pipeline (Phase 4)
├── tests/                     # Test suite
├── examples/                  # Usage examples
├── config/                    # Configuration files
├── pyproject.toml            # Project configuration
└── README.md                 # This file
```

## 🔧 Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/chunking --cov-report=html

# Run specific test file
pytest tests/test_models.py -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Type checking
mypy src/chunking

# Linting
ruff check src/ tests/
```

## 📖 Documentation

- **Implementation Plan**: See `IMPLEMENTATION_PLAN.md` for the complete 6-phase development plan
- **API Reference**: Coming soon (auto-generated from docstrings)
- **Examples**: See `examples/` directory

## 🗺️ Roadmap

### ✅ Phase 1: Foundation (Current)

- Core data models
- Configuration system
- Base abstract classes
- Utilities (tokenizers, text processing, logging)

### 🔜 Phase 2: Parsers (Upcoming)

- PDF parsers (unstructured, docling, pymupdf)
- Office format parsers (DOCX, PPTX)
- Web format parsers (HTML, Markdown)

### 🔜 Phase 3: Chunking Strategies

- Heading + Paragraph Aggregation chunker
- Simple chunkers (token-based, sentence-based)

### 🔜 Phase 4: Processing Pipeline

- Preprocessors and postprocessors
- Fluent API pipeline
- Batch processing

### 🔜 Phase 5: Testing & Documentation

- Comprehensive test suite
- Complete documentation
- Usage examples

### 🔜 Phase 6: Polish & Extensions

- Advanced features (LaTeX, equations, citations)
- Performance optimizations
- Enhanced academic document support

## 🤝 Contributing

Contributions are welcome! Please see `CONTRIBUTING.md` for guidelines (coming soon).

## 📄 License

MIT License - see `LICENSE` file for details

## 🙏 Acknowledgments

- Built for academic document processing and RAG applications
- Inspired by best practices in document chunking for LLMs

---

**Status**: Phase 1 (Foundation) ✅ Complete | Phase 2 (Parsers) 🔜 Coming Soon
