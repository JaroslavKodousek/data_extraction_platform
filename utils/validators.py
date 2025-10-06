"""
Input Validation Utilities
Validates user inputs and configurations.
"""

import re
from typing import Tuple, List, Dict, Any


def validate_attribute_name(name: str) -> Tuple[bool, str]:
    """
    Validate attribute name format.

    Args:
        name: Attribute name to validate

    Returns:
        Tuple of (is_valid, message)
    """
    if not name:
        return False, "Attribute name cannot be empty"

    if len(name) > 50:
        return False, "Attribute name must be 50 characters or less"

    # Check format: lowercase, alphanumeric + underscore
    if not re.match(r'^[a-z0-9_]+$', name):
        return False, "Attribute name must be lowercase, alphanumeric, and underscores only"

    # Check doesn't start with number
    if name[0].isdigit():
        return False, "Attribute name cannot start with a number"

    return True, "Valid attribute name"


def validate_description(description: str) -> Tuple[bool, str]:
    """
    Validate attribute description.

    Args:
        description: Description to validate

    Returns:
        Tuple of (is_valid, message)
    """
    if not description:
        return False, "Description cannot be empty"

    if len(description) < 10:
        return False, "Description must be at least 10 characters"

    if len(description) > 1000:
        return False, "Description must be 1000 characters or less"

    return True, "Valid description"


def validate_examples(examples: List[str], max_count: int = 10) -> Tuple[bool, str]:
    """
    Validate examples list.

    Args:
        examples: List of example values
        max_count: Maximum number of examples allowed

    Returns:
        Tuple of (is_valid, message)
    """
    if not examples:
        return True, "No examples provided (optional)"

    if len(examples) > max_count:
        return False, f"Maximum {max_count} examples allowed"

    # Check for empty examples
    if any(not ex.strip() for ex in examples):
        return False, "Examples cannot be empty"

    return True, "Valid examples"


def validate_attribute_definition(attribute: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate complete attribute definition.

    Args:
        attribute: Attribute definition dictionary

    Returns:
        Tuple of (is_valid, list of error messages)
    """
    errors = []

    # Validate name
    name = attribute.get('name', '')
    is_valid, msg = validate_attribute_name(name)
    if not is_valid:
        errors.append(f"Name: {msg}")

    # Validate description
    description = attribute.get('description', '')
    is_valid, msg = validate_description(description)
    if not is_valid:
        errors.append(f"Description: {msg}")

    # Validate data type
    valid_types = ['string', 'number', 'date', 'boolean', 'list']
    data_type = attribute.get('data_type', 'string')
    if data_type not in valid_types:
        errors.append(f"Data type must be one of: {', '.join(valid_types)}")

    # Validate examples if provided
    examples = attribute.get('examples', [])
    if examples:
        is_valid, msg = validate_examples(examples)
        if not is_valid:
            errors.append(f"Examples: {msg}")

    # Validate negative examples if provided
    negative_examples = attribute.get('negative_examples', [])
    if negative_examples:
        is_valid, msg = validate_examples(negative_examples)
        if not is_valid:
            errors.append(f"Negative examples: {msg}")

    return len(errors) == 0, errors


def validate_confidence_threshold(threshold: float) -> Tuple[bool, str]:
    """
    Validate confidence threshold value.

    Args:
        threshold: Confidence threshold (0.0 - 1.0)

    Returns:
        Tuple of (is_valid, message)
    """
    if not isinstance(threshold, (int, float)):
        return False, "Threshold must be a number"

    if threshold < 0.0 or threshold > 1.0:
        return False, "Threshold must be between 0.0 and 1.0"

    return True, "Valid threshold"


def check_duplicate_attributes(attributes: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
    """
    Check for duplicate attribute names.

    Args:
        attributes: List of attribute definitions

    Returns:
        Tuple of (is_unique, list of duplicate names)
    """
    names = [attr.get('name', '') for attr in attributes]
    duplicates = [name for name in names if names.count(name) > 1]
    duplicates = list(set(duplicates))  # Remove duplicate entries in the list

    return len(duplicates) == 0, duplicates


def sanitize_attribute_name(name: str) -> str:
    """
    Sanitize and format attribute name.

    Args:
        name: Raw attribute name

    Returns:
        Sanitized attribute name
    """
    # Convert to lowercase
    name = name.lower()

    # Replace spaces and hyphens with underscores
    name = re.sub(r'[\s\-]+', '_', name)

    # Remove invalid characters
    name = re.sub(r'[^a-z0-9_]', '', name)

    # Remove leading/trailing underscores
    name = name.strip('_')

    # Ensure doesn't start with number
    if name and name[0].isdigit():
        name = 'attr_' + name

    return name
