"""
Format Conversion Utilities
Handles data format conversions and transformations.
"""

import json
import csv
import io
from typing import Dict, Any, List
from datetime import datetime


def extraction_results_to_json(results: Dict[str, Any], indent: int = 2) -> str:
    """
    Convert extraction results to formatted JSON string.

    Args:
        results: Extraction results dictionary
        indent: JSON indentation level

    Returns:
        Formatted JSON string
    """
    return json.dumps(results, indent=indent, ensure_ascii=False)


def extraction_results_to_csv(results: Dict[str, Any]) -> str:
    """
    Convert extraction results to CSV format.

    Args:
        results: Extraction results dictionary

    Returns:
        CSV string
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(['Attribute', 'Value', 'Confidence', 'Context'])

    # Write data
    for attr_name, attr_data in results.items():
        writer.writerow([
            attr_name,
            attr_data.get('value', ''),
            attr_data.get('confidence', ''),
            attr_data.get('context', '')
        ])

    return output.getvalue()


def extraction_results_to_table(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Convert extraction results to table format for display.

    Args:
        results: Extraction results dictionary

    Returns:
        List of dictionaries suitable for pandas DataFrame
    """
    table_data = []

    for attr_name, attr_data in results.items():
        # Format attribute name for display
        display_name = attr_name.replace('_', ' ').title()

        # Format confidence as percentage
        confidence = attr_data.get('confidence', 0)
        confidence_pct = f"{confidence * 100:.1f}%" if confidence else "N/A"

        # Truncate context if too long
        context = attr_data.get('context', '')
        if len(context) > 150:
            context = context[:147] + '...'

        table_data.append({
            'Attribute': display_name,
            'Value': attr_data.get('value', 'N/A'),
            'Confidence': confidence_pct,
            'Confidence_Raw': confidence,  # For sorting/coloring
            'Context': context
        })

    return table_data


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted size string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def format_token_count(tokens: int) -> str:
    """
    Format token count with thousands separator.

    Args:
        tokens: Number of tokens

    Returns:
        Formatted string
    """
    return f"{tokens:,}"


def estimate_tokens_from_text(text: str) -> int:
    """
    Estimate token count from text (rough approximation).

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    # Rough estimate: 1 token ≈ 4 characters
    return len(text) // 4


def parse_examples_input(text: str) -> List[str]:
    """
    Parse examples from text input (one per line).

    Args:
        text: Multi-line text input

    Returns:
        List of examples
    """
    if not text:
        return []

    lines = text.strip().split('\n')
    return [line.strip() for line in lines if line.strip()]


def format_cost(cost: float) -> str:
    """
    Format cost in USD.

    Args:
        cost: Cost in dollars

    Returns:
        Formatted cost string
    """
    if cost < 0.01:
        return f"${cost:.4f}"
    elif cost < 1:
        return f"${cost:.3f}"
    else:
        return f"${cost:.2f}"


def create_download_filename(base_name: str, extension: str) -> str:
    """
    Create a download filename with timestamp.

    Args:
        base_name: Base filename
        extension: File extension (without dot)

    Returns:
        Filename with timestamp
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{base_name}_{timestamp}.{extension}"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.

    Args:
        text: Input text
        max_length: Maximum length
        suffix: Suffix to append if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def format_confidence_color(confidence: float) -> str:
    """
    Get color code based on confidence level.

    Args:
        confidence: Confidence value (0.0 - 1.0)

    Returns:
        Color name or hex code
    """
    if confidence >= 0.8:
        return "green"
    elif confidence >= 0.6:
        return "orange"
    else:
        return "red"


def dict_to_markdown_table(data: List[Dict[str, Any]], columns: List[str] = None) -> str:
    """
    Convert list of dictionaries to markdown table.

    Args:
        data: List of dictionaries
        columns: Columns to include (None = all)

    Returns:
        Markdown table string
    """
    if not data:
        return "No data"

    # Determine columns
    if columns is None:
        columns = list(data[0].keys())

    # Build header
    header = "| " + " | ".join(columns) + " |"
    separator = "|" + "|".join(["---" for _ in columns]) + "|"

    # Build rows
    rows = []
    for row in data:
        row_str = "| " + " | ".join(str(row.get(col, '')) for col in columns) + " |"
        rows.append(row_str)

    return "\n".join([header, separator] + rows)
