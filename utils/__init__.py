"""Utilities package for the Document Extraction Platform."""

from .validators import (
    validate_attribute_name,
    validate_description,
    validate_examples,
    validate_attribute_definition,
    validate_confidence_threshold,
    check_duplicate_attributes,
    sanitize_attribute_name
)
from .converters import (
    extraction_results_to_json,
    extraction_results_to_csv,
    extraction_results_to_table,
    format_file_size,
    format_token_count,
    estimate_tokens_from_text,
    parse_examples_input,
    format_cost,
    create_download_filename,
    truncate_text,
    format_confidence_color
)
from .helpers import (
    init_session_state,
    clear_results,
    clear_document,
    add_attribute,
    update_attribute,
    delete_attribute,
    clear_all_attributes,
    count_attributes,
    is_ready_for_extraction,
    get_extraction_summary,
    format_attribute_for_display,
    create_attribute_template
)

__all__ = [
    # Validators
    'validate_attribute_name',
    'validate_description',
    'validate_examples',
    'validate_attribute_definition',
    'validate_confidence_threshold',
    'check_duplicate_attributes',
    'sanitize_attribute_name',
    # Converters
    'extraction_results_to_json',
    'extraction_results_to_csv',
    'extraction_results_to_table',
    'format_file_size',
    'format_token_count',
    'estimate_tokens_from_text',
    'parse_examples_input',
    'format_cost',
    'create_download_filename',
    'truncate_text',
    'format_confidence_color',
    # Helpers
    'init_session_state',
    'clear_results',
    'clear_document',
    'add_attribute',
    'update_attribute',
    'delete_attribute',
    'clear_all_attributes',
    'count_attributes',
    'is_ready_for_extraction',
    'get_extraction_summary',
    'format_attribute_for_display',
    'create_attribute_template',
]
