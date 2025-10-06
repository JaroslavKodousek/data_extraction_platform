"""
Document Highlighter Service
Handles highlighting of extracted text in HTML documents.
"""

import re
from typing import Dict, List, Tuple, Any


class DocumentHighlighter:
    """Highlight extracted attributes in document HTML."""

    # Color palette for highlighting (10 distinct colors)
    HIGHLIGHT_COLORS = [
        '#FFD700',  # Gold
        '#87CEEB',  # Sky Blue
        '#98FB98',  # Pale Green
        '#FFB6C1',  # Light Pink
        '#DDA0DD',  # Plum
        '#F0E68C',  # Khaki
        '#B0C4DE',  # Light Steel Blue
        '#FFE4B5',  # Moccasin
        '#D8BFD8',  # Thistle
        '#FFDAB9',  # Peach Puff
    ]

    def __init__(self):
        """Initialize the highlighter."""
        self.color_map = {}
        self.current_color_index = 0

    def highlight_document(
        self,
        html_content: str,
        extraction_results: Dict[str, Any]
    ) -> Tuple[str, Dict[str, str]]:
        """
        Highlight extracted values in HTML document.

        Args:
            html_content: HTML content of the document
            extraction_results: Dictionary of extraction results

        Returns:
            Tuple of (highlighted_html, color_legend)
        """
        highlighted_html = html_content
        color_legend = {}

        # Sort attributes by value length (longest first) to avoid partial matches
        sorted_attributes = sorted(
            extraction_results.items(),
            key=lambda x: len(str(x[1].get('value', ''))) if x[1].get('value') else 0,
            reverse=True
        )

        for attr_name, attr_data in sorted_attributes:
            value = attr_data.get('value')

            if not value or value == 'null':
                continue

            # Get color for this attribute
            color = self._get_color_for_attribute(attr_name)
            color_legend[attr_name] = color

            # Try to highlight the value in the HTML
            highlighted_html = self._highlight_value_in_html(
                highlighted_html,
                str(value),
                attr_name,
                color
            )

        return highlighted_html, color_legend

    def _get_color_for_attribute(self, attr_name: str) -> str:
        """Get or assign a color for an attribute."""
        if attr_name not in self.color_map:
            self.color_map[attr_name] = self.HIGHLIGHT_COLORS[
                self.current_color_index % len(self.HIGHLIGHT_COLORS)
            ]
            self.current_color_index += 1

        return self.color_map[attr_name]

    def _highlight_value_in_html(
        self,
        html: str,
        value: str,
        attr_name: str,
        color: str
    ) -> str:
        """
        Highlight a specific value in HTML content.

        Args:
            html: HTML content
            value: Value to highlight
            attr_name: Attribute name (for tooltip)
            color: Highlight color

        Returns:
            HTML with highlighted value
        """
        # Simple case-insensitive search and replace
        # Find the first occurrence of the value (case-insensitive)
        value_lower = value.lower()
        html_lower = html.lower()

        # Find position
        pos = html_lower.find(value_lower)

        if pos == -1:
            # Try to find it without case sensitivity issues
            # by looking for partial matches
            return html

        # Check if it's inside an HTML tag (simple check)
        # Look backwards for < and > to see if we're inside a tag
        before_text = html[:pos]
        last_open = before_text.rfind('<')
        last_close = before_text.rfind('>')

        # If last < is after last >, we're inside a tag, skip it
        if last_open > last_close:
            return html

        # Get the actual value with original casing from HTML
        actual_value = html[pos:pos + len(value)]

        # Create highlight span
        highlight_span = (
            f'<mark style="background-color: {color}; padding: 2px 4px; '
            f'border-radius: 3px;" title="{attr_name}" data-attr="{attr_name}">'
            f'{actual_value}</mark>'
        )

        # Replace first occurrence
        highlighted_html = html[:pos] + highlight_span + html[pos + len(value):]

        return highlighted_html

    def generate_legend_html(self, color_legend: Dict[str, str]) -> str:
        """
        Generate HTML legend showing attribute colors.

        Args:
            color_legend: Dictionary mapping attribute names to colors

        Returns:
            HTML string for the legend
        """
        if not color_legend:
            return ""

        legend_items = []
        for attr_name, color in color_legend.items():
            # Format attribute name for display
            display_name = attr_name.replace('_', ' ').title()
            legend_items.append(
                f'<span style="display: inline-block; margin: 5px 10px;">'
                f'<span style="display: inline-block; width: 20px; height: 20px; '
                f'background-color: {color}; border: 1px solid #ccc; '
                f'border-radius: 3px; margin-right: 5px; vertical-align: middle;"></span>'
                f'<span style="vertical-align: middle;">{display_name}</span>'
                f'</span>'
            )

        legend_html = f'''
        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px;
                    margin-bottom: 20px; border: 1px solid #dee2e6;">
            <strong style="display: block; margin-bottom: 10px;">Highlighted Attributes:</strong>
            <div>{''.join(legend_items)}</div>
        </div>
        '''

        return legend_html

    def create_complete_html_document(
        self,
        highlighted_content: str,
        legend_html: str,
        title: str = "Document with Highlights"
    ) -> str:
        """
        Create a complete HTML document with styling.

        Args:
            highlighted_content: HTML content with highlights
            legend_html: Legend HTML
            title: Document title

        Returns:
            Complete HTML document string
        """
        html = f'''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #fff;
                }}
                .document-content {{
                    background-color: white;
                    padding: 30px;
                    border-radius: 5px;
                    border: 1px solid #dee2e6;
                    min-height: 400px;
                }}
                .document-content p {{
                    margin: 10px 0;
                    text-align: justify;
                }}
                mark {{
                    background-color: yellow;
                    padding: 2px 4px;
                    border-radius: 3px;
                    cursor: help;
                }}
                mark:hover {{
                    opacity: 0.8;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.2);
                }}
                h1 {{
                    color: #2c3e50;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 10px;
                }}
            </style>
        </head>
        <body>
            <h1>{title}</h1>
            {legend_html}
            {highlighted_content}
        </body>
        </html>
        '''

        return html

    def find_context_snippets(
        self,
        text: str,
        value: str,
        context_chars: int = 200
    ) -> List[str]:
        """
        Find context snippets around a value in text.

        Args:
            text: Full document text
            value: Value to find
            context_chars: Number of characters to include on each side

        Returns:
            List of context snippets
        """
        snippets = []

        # Case-insensitive search
        value_lower = value.lower()
        text_lower = text.lower()

        start_pos = 0
        while True:
            pos = text_lower.find(value_lower, start_pos)
            if pos == -1:
                break

            # Extract context
            context_start = max(0, pos - context_chars)
            context_end = min(len(text), pos + len(value) + context_chars)

            snippet = text[context_start:context_end]

            # Add ellipsis if truncated
            if context_start > 0:
                snippet = '...' + snippet
            if context_end < len(text):
                snippet = snippet + '...'

            snippets.append(snippet)
            start_pos = pos + len(value)

        return snippets

    def reset_colors(self):
        """Reset color assignments."""
        self.color_map = {}
        self.current_color_index = 0
