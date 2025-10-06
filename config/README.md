# Prompt Configuration Files

This directory contains the prompt templates and system prompts used by the Document Attribute Extraction Platform.

## Files

### `system_prompt.md`
The system-level prompt that defines the AI's role and core principles for document extraction.

**Purpose:**
- Establishes the AI as an expert extraction system
- Defines accuracy and confidence scoring principles
- Sets output format requirements

**When to modify:**
- To change the overall behavior or tone of the AI
- To add new core principles or guidelines
- To adjust confidence scoring criteria

### `extraction_prompt.md`
The main template for single-shot document attribute extraction.

**Purpose:**
- Provides structured format for presenting documents
- Shows attributes to extract with examples
- Includes JSON Schema for structured output
- Contains detailed extraction guidelines

**Template variables:**
- `{document_text}` - The document content to analyze
- `{attributes_text}` - Formatted list of attributes with descriptions
- `{schema_json}` - JSON Schema for validation

**When to modify:**
- To change the extraction instructions
- To add new guidelines or rules
- To adjust the output format requirements

### `validation_prompt.md`
Template for multi-pass extraction where results are validated and corrected.

**Purpose:**
- Reviews previously extracted data
- Corrects errors and improves accuracy
- Updates confidence scores based on verification

**Template variables:**
- `{document_text}` - Original document content
- `{results_json}` - Previous extraction results to validate
- `{schema_json}` - JSON Schema for validation

**When to modify:**
- To change validation criteria
- To add specific error correction rules
- To adjust confidence adjustment guidelines

### `chunk_prompt.md`
Template for processing large documents in chunks.

**Purpose:**
- Handles documents that exceed context window limits
- Processes one chunk at a time
- Maintains consistent extraction across chunks

**Template variables:**
- `{chunk_index}` - Current chunk number (1-indexed for display)
- `{total_chunks}` - Total number of chunks
- `{document_chunk}` - Content of current chunk
- `{attr_list}` - List of attributes to find
- `{schema_json}` - JSON Schema for validation

**When to modify:**
- To adjust chunk processing behavior
- To add chunk-specific rules
- To change how attributes are handled across chunks

## Customization Guide

### How to Modify Prompts

1. **Make a backup** of the original file before editing
2. **Test changes incrementally** to see their effect
3. **Maintain the template variables** (text in `{curly braces}`)
4. **Keep the visual separators** (═══) for readability
5. **Follow the existing structure** unless major changes are needed

### Best Practices

- **Be specific**: Clear, detailed instructions produce better results
- **Use examples**: Show what good output looks like
- **Format matters**: Use visual structure to make prompts scannable
- **Test thoroughly**: Try prompts with various document types
- **Version control**: Track changes to prompts over time

### Template Variable Syntax

All prompts use Python's `.format()` method for variable substitution:

```python
template = "Hello {name}, you are {age} years old."
result = template.format(name="Alice", age=30)
# Output: "Hello Alice, you are 30 years old."
```

**Important:** Do not remove or rename template variables without updating the corresponding code in `config/prompts.py`.

## Integration with Code

The prompt templates are loaded by `config/prompts.py`:

```python
from config.prompts import (
    load_system_prompt,
    build_extraction_prompt,
    build_validation_prompt,
    build_chunk_prompt
)
```

Each function:
1. Loads the markdown template file
2. Generates the JSON Schema from attribute definitions
3. Formats attribute descriptions
4. Substitutes template variables
5. Returns the complete prompt

## Fallback Behavior

If a template file is missing or cannot be read:
- The system uses **inline fallback prompts** defined in `prompts.py`
- This ensures the application continues working even if files are deleted
- The fallback prompts are identical to the original templates

## Version History

- **v1.1.0** (2025-10-06) - Separated prompts into external markdown files
- **v1.0.0** - Initial implementation with inline prompts

---

**© 2025 Jaroslav Koďousek** | [LinkedIn](https://www.linkedin.com/in/jaroslav-kodousek/)
