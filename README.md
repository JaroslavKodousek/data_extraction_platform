# Document Attribute Extraction Platform

A Streamlit-based web application that enables users to upload documents and extract specific attributes using AI models via OpenRouter API.

![Platform Screenshot](https://via.placeholder.com/800x400?text=Document+Extraction+Platform)

## Features

- 📄 **Multiple Document Formats**: Support for PDF (text and scanned), DOCX, and TXT files
- 🤖 **AI-Powered Extraction**: Use various AI models through OpenRouter API
- 🎯 **Custom Attributes**: Define your own extraction criteria with examples
- 🖍️ **Document Highlighting**: Visual highlighting of extracted text in original document
- 📊 **Export Options**: Download results as JSON or CSV
- 🔍 **OCR Support**: Automatic detection and processing of scanned documents
- 💰 **Cost Tracking**: Real-time token usage and cost estimation

## Supported Document Formats

- **PDF**: Both machine-readable and image-based (scanned)
- **DOCX**: Microsoft Word documents
- **TXT**: Plain text files

Maximum file size: 50MB

## Installation

### Prerequisites

- Python 3.10 or higher
- OpenRouter API key ([Get one here](https://openrouter.ai/))
- Tesseract OCR (for scanned PDF processing)

### Windows

1. Clone the repository:
```bash
git clone https://github.com/yourusername/data_extraction_platform.git
cd data_extraction_platform
```

2. Create and activate virtual environment:
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Tesseract OCR (for scanned PDFs):
   - Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
   - Add Tesseract to PATH or set environment variable

### Linux/Mac

1. Clone the repository:
```bash
git clone https://github.com/yourusername/data_extraction_platform.git
cd data_extraction_platform
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Tesseract OCR:
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract
```

## Usage

### Starting the Application

Run the Streamlit app:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

### Quick Start Guide

1. **Configure API** (Choose one method)

   **Method A - Using .env file (Recommended)**:
   ```bash
   # Copy the example file
   cp .env.example .env

   # Edit .env and add your API key
   OPENROUTER_API_KEY=your_actual_api_key_here
   DEFAULT_MODEL=anthropic/claude-sonnet-4.5
   ```

   **Method B - Enter manually**:
   - Enter your OpenRouter API key in the sidebar
   - Click "Validate API Key"
   - Select your preferred AI model

2. **Upload Document**
   - Drag and drop or select a document (PDF, DOCX, or TXT)
   - Click "Process Document"
   - Wait for processing to complete

3. **Define Attributes**
   - Click "Add New Attribute"
   - Enter attribute name (e.g., `invoice_number`)
   - Provide clear description
   - Optionally add examples
   - Click "Add Attribute"
   - Repeat for all attributes you want to extract

4. **Extract**
   - Click "Extract Attributes" button
   - View results in the Results tab
   - Download results as JSON or CSV

### Example: Extracting Invoice Data

#### Attribute 1: Invoice Number
- **Name**: `invoice_number`
- **Description**: The unique invoice identifier, typically labeled as "Invoice #" or "Invoice Number"
- **Data Type**: String
- **Examples**: INV-2024-001, 240315, 2024-03-001
- **Not**: PO-123, Order #456

#### Attribute 2: Total Amount
- **Name**: `total_amount`
- **Description**: The final total amount due, including all taxes and fees
- **Data Type**: Number
- **Examples**: $1,234.56, 1234.56 USD, €999.99
- **Not**: Subtotal, Tax Amount

## Project Structure

```
document-extractor/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── .env.example               # Environment variables template
├── config/
│   ├── __init__.py
│   ├── models.py              # OpenRouter model configurations
│   └── prompts.py             # Prompt templates
├── services/
│   ├── __init__.py
│   ├── document_processor.py  # Document reading and conversion
│   ├── openrouter_client.py   # API integration
│   └── highlighter.py         # Document highlighting logic
└── utils/
    ├── __init__.py
    ├── validators.py          # Input validation
    ├── converters.py          # Format converters
    └── helpers.py             # Utility functions
```

## Configuration

### Environment Variables

Create a `.env` file from the example:
```bash
cp .env.example .env
```

Edit `.env` and configure:
```env
OPENROUTER_API_KEY=your_api_key_here
DEFAULT_MODEL=anthropic/claude-sonnet-4.5
DEFAULT_CONFIDENCE_THRESHOLD=0.7
DEFAULT_STRATEGY=single-shot
```

### Model Selection

The platform supports **20 latest and most popular models** from OpenRouter:

**🆓 Free Models:**
1. **Grok 4 Fast (free)** - X.AI's fast model, no cost
2. **DeepSeek V3.1 (free)** - Great for coding and reasoning

**💎 Premium Models:**
3. **Claude Sonnet 4.5** ⭐ - Latest Claude, newest and most capable
4. **Gemini 2.5 Flash** - Ultra-fast with 1M token context
5. **GPT-5** - Most advanced OpenAI model
6. **Claude Sonnet 4** - Powerful and balanced
7. **Gemini 2.5 Pro** - 2M token context window
8. **GPT-4.1 Mini** - Cost-effective and fast
9. **Grok Code Fast 1** - X.AI's coding specialist

**📊 More Options:**
- Gemini 2.0 Flash, Gemini 2.5 Flash Lite
- DeepSeek V3 0324, Grok 4 Fast (paid)
- GLM 4.6, Claude 3.7 Sonnet
- GPT-4o Mini, Llama 3.1 8B Instruct
- And more...

Free models are marked with 🆓 in the dropdown. You can also use custom models by entering the model ID.

## Advanced Features

### Attribute Templates

Pre-built templates for common documents:

- **Invoice**: invoice_number, invoice_date, total_amount, vendor_name
- **Resume**: candidate_name, email, phone, skills

Load a template from the dropdown to quickly start extracting.

### Confidence Threshold

Adjust the confidence threshold slider (0.0 - 1.0) to filter results:
- **0.8+**: High confidence (green)
- **0.6-0.8**: Medium confidence (yellow)
- **<0.6**: Low confidence (red)

### Multi-Pass Extraction

For higher accuracy on complex documents:
1. Select "multi-pass" strategy in sidebar
2. The system will perform extraction and validation
3. Takes longer but provides better results

## Troubleshooting

### Common Issues

**Issue**: "API key validation failed"
- **Solution**: Verify your OpenRouter API key is correct and active

**Issue**: "OCR processing failed"
- **Solution**: Ensure Tesseract OCR is installed and in PATH

**Issue**: "Document too large"
- **Solution**: Documents over 50MB are not supported. Try splitting the document.

**Issue**: "No attributes extracted"
- **Solution**:
  - Make descriptions more specific
  - Add examples
  - Try a different model
  - Check if document contains the information

### Logging

Enable debug mode to see detailed logs:
```bash
streamlit run app.py --logger.level=debug
```

## Performance Tips

1. **Choose the right model**:
   - Use GPT-4o Mini or Claude Haiku for simple extractions
   - Use GPT-4o or Claude Opus for complex documents

2. **Optimize descriptions**:
   - Be specific about what to extract
   - Include examples when possible
   - Use negative examples to avoid confusion

3. **Document size**:
   - Larger documents use more tokens and cost more
   - Consider extracting from specific sections

## API Costs

Estimated costs per 1,000 tokens:

| Model | Input | Output |
|-------|-------|--------|
| GPT-4o | $0.005 | $0.015 |
| Claude 3.5 Sonnet | $0.003 | $0.015 |
| Claude Haiku | $0.00025 | $0.00125 |
| GPT-4o Mini | $0.00015 | $0.0006 |

Typical invoice extraction uses 2,000-5,000 tokens (~$0.01-0.05 per document).

## Development

### Running Tests

```bash
pytest tests/
```

### Code Style

```bash
# Format code
black .

# Check style
flake8 .
```

## Roadmap

### Phase 2 (Planned)
- [ ] Batch processing multiple documents
- [ ] Save and load attribute templates
- [ ] Validation rules (regex, ranges)
- [ ] Session history
- [ ] Improved error handling

### Phase 3 (Future)
- [ ] Multi-language support
- [ ] Document comparison mode
- [ ] API endpoint for integration
- [ ] User authentication
- [ ] Database storage

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/data_extraction_platform/issues)
- **Developer**: [Jaroslav Koďousek](https://www.linkedin.com/in/jaroslav-kodousek/)

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Powered by [OpenRouter](https://openrouter.ai/)
- OCR by [Tesseract](https://github.com/tesseract-ocr/tesseract)

## Security

- API keys are stored in session state only (not persistent)
- Support for .env file for secure API key storage
- No data is stored on servers
- All processing is done client-side or via OpenRouter API

## Changelog

### Version 1.1.0 (2025-10-06)
- Added .env file support for API key management
- Updated to 20 latest OpenRouter models
- Added free models (Grok 4 Fast, DeepSeek V3.1)
- Added Claude Sonnet 4.5, GPT-5, Gemini 2.5 Flash
- Free models marked with 🆓 emoji
- Improved model descriptions and cost tracking

### Version 1.0.0 (2025-10-06)
- Initial release
- Support for PDF, DOCX, TXT
- 10 pre-configured AI models
- Attribute extraction with highlighting
- Export to JSON/CSV
- OCR support for scanned documents

---

**© 2025 [Jaroslav Koďousek](https://www.linkedin.com/in/jaroslav-kodousek/) | Document Attribute Extraction Platform**
