"""
Validation utilities.

This module provides validation functions for files, formats, and configurations.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class FileValidationError(Exception):
    """Raised when file validation fails."""
    pass


class ConfigValidationError(Exception):
    """Raised when configuration validation fails."""
    pass


def validate_file_exists(file_path: str) -> None:
    """
    Validate that a file exists.

    Args:
        file_path: Path to the file

    Raises:
        FileValidationError: If file doesn't exist or not accessible
    """
    path = Path(file_path)

    if not path.exists():
        raise FileValidationError(f"File not found: {file_path}")

    if not path.is_file():
        raise FileValidationError(f"Not a file: {file_path}")

    if not os.access(path, os.R_OK):
        raise FileValidationError(f"File is not readable: {file_path}")


def validate_file_format(
    file_path: str,
    allowed_formats: List[str],
    case_sensitive: bool = False
) -> None:
    """
    Validate that a file has an allowed format/extension.

    Args:
        file_path: Path to the file
        allowed_formats: List of allowed extensions (e.g., ['.pdf', '.docx'])
        case_sensitive: Whether extension matching is case-sensitive

    Raises:
        FileValidationError: If format is not allowed
    """
    path = Path(file_path)
    extension = path.suffix

    if not case_sensitive:
        extension = extension.lower()
        allowed_formats = [fmt.lower() for fmt in allowed_formats]

    # Add dot prefix if missing
    allowed_formats = [fmt if fmt.startswith('.') else f'.{fmt}' for fmt in allowed_formats]

    if extension not in allowed_formats:
        raise FileValidationError(
            f"Unsupported file format: {extension}. "
            f"Allowed formats: {', '.join(allowed_formats)}"
        )


def validate_file_size(
    file_path: str,
    max_size_mb: Optional[float] = None,
    min_size_bytes: int = 1
) -> None:
    """
    Validate file size constraints.

    Args:
        file_path: Path to the file
        max_size_mb: Maximum file size in megabytes (None for no limit)
        min_size_bytes: Minimum file size in bytes

    Raises:
        FileValidationError: If size constraints are violated
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileValidationError(f"File not found: {file_path}")

    size_bytes = path.stat().st_size

    if size_bytes < min_size_bytes:
        raise FileValidationError(
            f"File is too small: {size_bytes} bytes (minimum: {min_size_bytes} bytes)"
        )

    if max_size_mb is not None:
        max_size_bytes = max_size_mb * 1024 * 1024
        if size_bytes > max_size_bytes:
            size_mb = size_bytes / (1024 * 1024)
            raise FileValidationError(
                f"File is too large: {size_mb:.2f} MB (maximum: {max_size_mb} MB)"
            )


def validate_config(config: Any, required_fields: List[str]) -> None:
    """
    Validate that a configuration object has required fields.

    Args:
        config: Configuration object (dict or object with attributes)
        required_fields: List of required field names

    Raises:
        ConfigValidationError: If required fields are missing
    """
    missing_fields = []

    for field in required_fields:
        if isinstance(config, dict):
            if field not in config:
                missing_fields.append(field)
        else:
            if not hasattr(config, field):
                missing_fields.append(field)

    if missing_fields:
        raise ConfigValidationError(
            f"Missing required configuration fields: {', '.join(missing_fields)}"
        )


def validate_config_values(config: Dict[str, Any], schema: Dict[str, Any]) -> None:
    """
    Validate configuration values against a schema.

    Args:
        config: Configuration dictionary
        schema: Schema dictionary with validation rules
                Example: {"field_name": {"type": int, "min": 0, "max": 100}}

    Raises:
        ConfigValidationError: If validation fails
    """
    for field, rules in schema.items():
        if field not in config:
            if rules.get("required", False):
                raise ConfigValidationError(f"Required field missing: {field}")
            continue

        value = config[field]

        # Type validation
        if "type" in rules:
            expected_type = rules["type"]
            if not isinstance(value, expected_type):
                raise ConfigValidationError(
                    f"Field '{field}' must be of type {expected_type.__name__}, "
                    f"got {type(value).__name__}"
                )

        # Range validation for numeric types
        if isinstance(value, (int, float)):
            if "min" in rules and value < rules["min"]:
                raise ConfigValidationError(
                    f"Field '{field}' must be >= {rules['min']}, got {value}"
                )
            if "max" in rules and value > rules["max"]:
                raise ConfigValidationError(
                    f"Field '{field}' must be <= {rules['max']}, got {value}"
                )

        # Choices validation
        if "choices" in rules and value not in rules["choices"]:
            raise ConfigValidationError(
                f"Field '{field}' must be one of {rules['choices']}, got {value}"
            )


def validate_positive_integer(value: int, name: str = "value") -> None:
    """
    Validate that a value is a positive integer.

    Args:
        value: Value to validate
        name: Name of the value for error messages

    Raises:
        ConfigValidationError: If validation fails
    """
    if not isinstance(value, int):
        raise ConfigValidationError(f"{name} must be an integer, got {type(value).__name__}")
    
    if value <= 0:
        raise ConfigValidationError(f"{name} must be positive, got {value}")


def validate_non_empty_string(value: str, name: str = "value") -> None:
    """
    Validate that a value is a non-empty string.

    Args:
        value: Value to validate
        name: Name of the value for error messages

    Raises:
        ConfigValidationError: If validation fails
    """
    if not isinstance(value, str):
        raise ConfigValidationError(f"{name} must be a string, got {type(value).__name__}")
    
    if not value.strip():
        raise ConfigValidationError(f"{name} cannot be empty")
