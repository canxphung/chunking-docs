"""
Logging configuration for the chunking system.

This module provides structured logging with context support.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


# Default log format
DEFAULT_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DETAILED_FORMAT = (
    "%(asctime)s - %(name)s - %(levelname)s - "
    "%(filename)s:%(lineno)d - %(funcName)s - %(message)s"
)


def setup_logging(
    level: int = logging.INFO,
    log_file: Optional[str] = None,
    detailed: bool = False
) -> None:
    """
    Set up logging configuration for the entire package.

    Args:
        level: Logging level (e.g., logging.INFO, logging.DEBUG)
        log_file: Optional path to log file
        detailed: Whether to use detailed format with file/line info
    """
    format_string = DETAILED_FORMAT if detailed else DEFAULT_FORMAT
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format=format_string,
        handlers=[]  # Clear default handlers
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(logging.Formatter(format_string))
    logging.root.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(DETAILED_FORMAT))
        logging.root.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a module.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class ContextLogger:
    """
    Logger wrapper that adds context to log messages.

    Example:
        >>> logger = ContextLogger("my_module", {"file": "document.pdf"})
        >>> logger.info("Processing started")
        # Output: ... - my_module - INFO - [file=document.pdf] Processing started
    """

    def __init__(self, name: str, context: Optional[dict] = None):
        """
        Initialize context logger.

        Args:
            name: Logger name
            context: Context dictionary to include in messages
        """
        self.logger = logging.getLogger(name)
        self.context = context or {}

    def _format_message(self, message: str) -> str:
        """Format message with context."""
        if not self.context:
            return message

        context_str = " ".join(f"{k}={v}" for k, v in self.context.items())
        return f"[{context_str}] {message}"

    def debug(self, message: str, **kwargs) -> None:
        """Log debug message with context."""
        self.logger.debug(self._format_message(message), **kwargs)

    def info(self, message: str, **kwargs) -> None:
        """Log info message with context."""
        self.logger.info(self._format_message(message), **kwargs)

    def warning(self, message: str, **kwargs) -> None:
        """Log warning message with context."""
        self.logger.warning(self._format_message(message), **kwargs)

    def error(self, message: str, **kwargs) -> None:
        """Log error message with context."""
        self.logger.error(self._format_message(message), **kwargs)

    def exception(self, message: str, **kwargs) -> None:
        """Log exception message with context."""
        self.logger.exception(self._format_message(message), **kwargs)

    def update_context(self, **kwargs) -> None:
        """Update the context dictionary."""
        self.context.update(kwargs)

    def clear_context(self) -> None:
        """Clear the context dictionary."""
        self.context.clear()
