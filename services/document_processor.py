"""
Document Processing Service
Handles document upload, text extraction, and format conversion.
"""

import io
from typing import Dict, Tuple, Optional
from pathlib import Path
import docx
import fitz  # PyMuPDF
import pdfplumber
from PIL import Image
import pytesseract


class DocumentProcessor:
    """Process documents and extract text content."""

    SUPPORTED_FORMATS = ['.docx', '.pdf', '.txt']
    MIN_CHARS_PER_PAGE = 100  # Threshold for OCR detection

    def __init__(self):
        """Initialize the document processor."""
        self.last_processed_doc = None
        self.last_format = None

    def validate_file(self, file_path: str, file_bytes: bytes = None) -> Tuple[bool, str]:
        """
        Validate uploaded file.

        Args:
            file_path: Path or name of the file
            file_bytes: File content in bytes

        Returns:
            Tuple of (is_valid, message)
        """
        # Check file extension
        extension = Path(file_path).suffix.lower()
        if extension not in self.SUPPORTED_FORMATS:
            return False, f"Unsupported format. Supported: {', '.join(self.SUPPORTED_FORMATS)}"

        # Check file size (50MB limit)
        if file_bytes and len(file_bytes) > 50 * 1024 * 1024:
            return False, "File size exceeds 50MB limit"

        return True, "File is valid"

    def process_document(self, file_path: str, file_bytes: bytes) -> Dict[str, any]:
        """
        Process a document and extract text.

        Args:
            file_path: Name of the uploaded file
            file_bytes: File content in bytes

        Returns:
            Dictionary containing:
                - text: Extracted text content
                - format: File format (docx, pdf, txt)
                - pages: Number of pages (if applicable)
                - is_ocr: Whether OCR was used
                - status: Processing status message
        """
        extension = Path(file_path).suffix.lower()
        self.last_format = extension

        try:
            if extension == '.txt':
                return self._process_txt(file_bytes)
            elif extension == '.docx':
                return self._process_docx(file_bytes)
            elif extension == '.pdf':
                return self._process_pdf(file_bytes)
            else:
                return {
                    'text': '',
                    'format': extension,
                    'pages': 0,
                    'is_ocr': False,
                    'status': 'error',
                    'error': 'Unsupported format'
                }
        except Exception as e:
            return {
                'text': '',
                'format': extension,
                'pages': 0,
                'is_ocr': False,
                'status': 'error',
                'error': str(e)
            }

    def _process_txt(self, file_bytes: bytes) -> Dict:
        """Process plain text file."""
        try:
            text = file_bytes.decode('utf-8')
            return {
                'text': text,
                'format': 'txt',
                'pages': 1,
                'is_ocr': False,
                'status': 'success'
            }
        except UnicodeDecodeError:
            # Try with different encoding
            text = file_bytes.decode('latin-1')
            return {
                'text': text,
                'format': 'txt',
                'pages': 1,
                'is_ocr': False,
                'status': 'success',
                'warning': 'File decoded with latin-1 encoding'
            }

    def _process_docx(self, file_bytes: bytes) -> Dict:
        """Process DOCX file."""
        doc = docx.Document(io.BytesIO(file_bytes))

        # Extract text from paragraphs
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text)
                if row_text:
                    text_parts.append(' | '.join(row_text))

        text = '\n'.join(text_parts)

        return {
            'text': text,
            'format': 'docx',
            'pages': len(doc.paragraphs) // 50 + 1,  # Rough estimate
            'is_ocr': False,
            'status': 'success'
        }

    def _process_pdf(self, file_bytes: bytes) -> Dict:
        """Process PDF file with fallback to OCR."""
        # First attempt: Extract text with PyMuPDF
        try:
            pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
            text_parts = []
            total_chars = 0

            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                page_text = page.get_text()
                text_parts.append(page_text)
                total_chars += len(page_text.strip())

            pdf_document.close()

            # Check if we got enough text (machine-readable)
            avg_chars_per_page = total_chars / len(text_parts) if text_parts else 0

            if avg_chars_per_page >= self.MIN_CHARS_PER_PAGE:
                # Success with text extraction
                return {
                    'text': '\n\n'.join(text_parts),
                    'format': 'pdf',
                    'pages': len(text_parts),
                    'is_ocr': False,
                    'status': 'success'
                }
            else:
                # Fall back to OCR
                return self._process_pdf_with_ocr(file_bytes)

        except Exception as e:
            # Try OCR as fallback
            try:
                return self._process_pdf_with_ocr(file_bytes)
            except Exception as ocr_error:
                return {
                    'text': '',
                    'format': 'pdf',
                    'pages': 0,
                    'is_ocr': False,
                    'status': 'error',
                    'error': f"Text extraction failed: {str(e)}. OCR also failed: {str(ocr_error)}"
                }

    def _process_pdf_with_ocr(self, file_bytes: bytes) -> Dict:
        """Process PDF using OCR (for scanned documents)."""
        pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
        text_parts = []

        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]

            # Render page to image
            pix = page.get_pixmap(matrix=fitz.Matrix(300/72, 300/72))  # 300 DPI
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            # Perform OCR
            page_text = pytesseract.image_to_string(img)
            text_parts.append(page_text)

        pdf_document.close()

        return {
            'text': '\n\n'.join(text_parts),
            'format': 'pdf',
            'pages': len(text_parts),
            'is_ocr': True,
            'status': 'success',
            'warning': 'Document was processed using OCR (scanned/image-based PDF)'
        }

    def convert_to_html(self, processed_doc: Dict) -> str:
        """
        Convert processed document to HTML for highlighting.

        Args:
            processed_doc: Processed document dictionary

        Returns:
            HTML string
        """
        text = processed_doc.get('text', '')

        # Simple HTML conversion - preserve line breaks and paragraphs
        paragraphs = text.split('\n\n')
        html_parts = ['<div class="document-content">']

        for para in paragraphs:
            if para.strip():
                # Escape HTML special characters
                para_escaped = (
                    para.replace('&', '&amp;')
                        .replace('<', '&lt;')
                        .replace('>', '&gt;')
                        .replace('"', '&quot;')
                        .replace("'", '&#39;')
                )
                # Replace single newlines with <br>
                para_escaped = para_escaped.replace('\n', '<br>')
                html_parts.append(f'<p>{para_escaped}</p>')

        html_parts.append('</div>')

        return '\n'.join(html_parts)

    def get_document_info(self, processed_doc: Dict) -> Dict[str, str]:
        """
        Get human-readable document information.

        Args:
            processed_doc: Processed document dictionary

        Returns:
            Dictionary with document info
        """
        info = {
            'Format': processed_doc.get('format', 'unknown').upper(),
            'Pages': str(processed_doc.get('pages', 'N/A')),
            'Characters': f"{len(processed_doc.get('text', '')):,}",
            'Processing': 'OCR' if processed_doc.get('is_ocr') else 'Text Extraction'
        }

        if processed_doc.get('warning'):
            info['Warning'] = processed_doc['warning']

        return info

    def chunk_document(self, text: str, max_tokens: int = 8000, overlap: int = 200) -> list[str]:
        """
        Split document into chunks for processing.

        Args:
            text: Document text
            max_tokens: Maximum tokens per chunk (rough estimate: 1 token ≈ 4 chars)
            overlap: Characters to overlap between chunks

        Returns:
            List of text chunks
        """
        max_chars = max_tokens * 4  # Rough conversion

        if len(text) <= max_chars:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + max_chars

            # Try to break at paragraph boundary
            if end < len(text):
                # Look for paragraph break near the end
                break_point = text.rfind('\n\n', start, end)
                if break_point > start + (max_chars // 2):
                    end = break_point
                else:
                    # Look for sentence break
                    for punct in ['. ', '! ', '? ', '\n']:
                        break_point = text.rfind(punct, start, end)
                        if break_point > start + (max_chars // 2):
                            end = break_point + len(punct)
                            break

            chunks.append(text[start:end])
            start = end - overlap  # Overlap for context

        return chunks
