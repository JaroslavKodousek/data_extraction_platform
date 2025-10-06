"""
Helper Utilities
General utility functions for the application.
"""

import os
import streamlit as st
from typing import Dict, Any, List


def init_session_state():
    """Initialize Streamlit session state variables."""
    # Load API key from environment if available
    env_api_key = os.getenv('OPENROUTER_API_KEY', '')
    env_model = os.getenv('DEFAULT_MODEL', 'anthropic/claude-sonnet-4.5')
    env_threshold = float(os.getenv('DEFAULT_CONFIDENCE_THRESHOLD', '0.7'))
    env_strategy = os.getenv('DEFAULT_STRATEGY', 'single-shot')

    defaults = {
        'api_key': env_api_key,
        'api_key_valid': False,
        'selected_model': env_model,
        'uploaded_file': None,
        'processed_document': None,
        'attributes': [],
        'extraction_results': None,
        'last_extraction_time': None,
        'extraction_strategy': env_strategy,
        'confidence_threshold': env_threshold,
        'current_tab': 'setup',
    }

    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

    # Auto-validate API key if loaded from .env
    if env_api_key and not st.session_state.api_key_valid:
        st.session_state.api_key = env_api_key


def clear_results():
    """Clear extraction results from session state."""
    st.session_state.extraction_results = None
    st.session_state.last_extraction_time = None


def clear_document():
    """Clear uploaded document and results."""
    st.session_state.uploaded_file = None
    st.session_state.processed_document = None
    clear_results()


def get_attribute_by_name(name: str) -> Dict[str, Any] | None:
    """
    Get attribute definition by name.

    Args:
        name: Attribute name

    Returns:
        Attribute dictionary or None if not found
    """
    for attr in st.session_state.attributes:
        if attr.get('name') == name:
            return attr
    return None


def add_attribute(attribute: Dict[str, Any]) -> bool:
    """
    Add attribute to session state.

    Args:
        attribute: Attribute definition

    Returns:
        True if added successfully, False if duplicate
    """
    # Check for duplicates
    if get_attribute_by_name(attribute['name']):
        return False

    st.session_state.attributes.append(attribute)
    return True


def update_attribute(name: str, updated_attribute: Dict[str, Any]) -> bool:
    """
    Update existing attribute.

    Args:
        name: Current attribute name
        updated_attribute: Updated attribute definition

    Returns:
        True if updated successfully
    """
    for i, attr in enumerate(st.session_state.attributes):
        if attr.get('name') == name:
            st.session_state.attributes[i] = updated_attribute
            return True
    return False


def delete_attribute(name: str) -> bool:
    """
    Delete attribute by name.

    Args:
        name: Attribute name

    Returns:
        True if deleted successfully
    """
    for i, attr in enumerate(st.session_state.attributes):
        if attr.get('name') == name:
            st.session_state.attributes.pop(i)
            return True
    return False


def clear_all_attributes():
    """Clear all attributes from session state."""
    st.session_state.attributes = []


def count_attributes() -> int:
    """Get count of defined attributes."""
    return len(st.session_state.attributes)


def is_ready_for_extraction() -> bool:
    """
    Check if all prerequisites for extraction are met.

    Returns:
        True if ready to extract
    """
    return (
        st.session_state.api_key_valid and
        st.session_state.processed_document is not None and
        count_attributes() > 0
    )


def get_extraction_summary() -> Dict[str, Any]:
    """
    Get summary of extraction results.

    Returns:
        Dictionary with summary statistics
    """
    if not st.session_state.extraction_results:
        return {}

    results = st.session_state.extraction_results
    data = results.get('data', {})

    total_attributes = count_attributes()
    extracted_count = sum(1 for v in data.values() if v.get('value') is not None)
    high_confidence = sum(
        1 for v in data.values()
        if v.get('confidence', 0) >= 0.8 and v.get('value') is not None
    )

    return {
        'total_attributes': total_attributes,
        'extracted_count': extracted_count,
        'not_found': total_attributes - extracted_count,
        'high_confidence': high_confidence,
        'tokens_used': results.get('tokens_used', {}).get('total', 0)
    }


def format_attribute_for_display(attribute: Dict[str, Any]) -> str:
    """
    Format attribute definition for display.

    Args:
        attribute: Attribute definition

    Returns:
        Formatted string
    """
    lines = [
        f"**{attribute['name']}** ({attribute.get('data_type', 'string')})",
        f"Description: {attribute['description']}"
    ]

    if attribute.get('examples'):
        examples = attribute['examples']
        if isinstance(examples, list):
            examples_str = ", ".join(f'"{ex}"' for ex in examples[:3])
        else:
            examples_str = examples
        lines.append(f"Examples: {examples_str}")

    if attribute.get('negative_examples'):
        neg_examples = attribute['negative_examples']
        if isinstance(neg_examples, list):
            neg_examples_str = ", ".join(f'"{ex}"' for ex in neg_examples[:3])
        else:
            neg_examples_str = neg_examples
        lines.append(f"Not: {neg_examples_str}")

    return "\n".join(lines)


def show_success_message(message: str):
    """Show success message with icon."""
    st.success(f"✓ {message}")


def show_error_message(message: str):
    """Show error message with icon."""
    st.error(f"✗ {message}")


def show_warning_message(message: str):
    """Show warning message with icon."""
    st.warning(f"⚠ {message}")


def show_info_message(message: str):
    """Show info message with icon."""
    st.info(f"ℹ {message}")


def create_attribute_template(template_name: str) -> List[Dict[str, Any]]:
    """
    Create attribute definitions from template.

    Args:
        template_name: Name of the template

    Returns:
        List of attribute definitions
    """
    templates = {
        'invoice': [
            {
                'name': 'invoice_number',
                'description': 'The unique invoice identifier, typically labeled as "Invoice #" or "Invoice Number"',
                'data_type': 'string',
                'examples': ['INV-2024-001', '240315', '2024-03-001'],
                'negative_examples': ['PO-123', 'Order #456']
            },
            {
                'name': 'invoice_date',
                'description': 'The date the invoice was issued',
                'data_type': 'date',
                'examples': ['2024-03-15', 'March 15, 2024', '03/15/2024'],
                'negative_examples': ['Due date', 'Payment date']
            },
            {
                'name': 'total_amount',
                'description': 'The final total amount due, including all taxes and fees',
                'data_type': 'number',
                'examples': ['$1,234.56', '1234.56 USD', '€999.99'],
                'negative_examples': ['Subtotal', 'Tax Amount']
            },
            {
                'name': 'vendor_name',
                'description': 'The name of the company or person issuing the invoice',
                'data_type': 'string',
                'examples': ['Acme Corporation', 'John Doe Services LLC'],
                'negative_examples': ['Bill To', 'Customer Name']
            }
        ],
        'resume': [
            {
                'name': 'candidate_name',
                'description': 'Full name of the candidate',
                'data_type': 'string',
                'examples': ['John Smith', 'Jane Doe'],
                'negative_examples': []
            },
            {
                'name': 'email',
                'description': 'Email address of the candidate',
                'data_type': 'string',
                'examples': ['john@example.com', 'jane.doe@email.com'],
                'negative_examples': []
            },
            {
                'name': 'phone',
                'description': 'Phone number of the candidate',
                'data_type': 'string',
                'examples': ['(555) 123-4567', '+1-555-123-4567'],
                'negative_examples': []
            },
            {
                'name': 'skills',
                'description': 'Key skills listed in the resume',
                'data_type': 'list',
                'examples': ['Python, JavaScript, SQL', 'Project Management, Agile'],
                'negative_examples': []
            }
        ]
    }

    return templates.get(template_name, [])
