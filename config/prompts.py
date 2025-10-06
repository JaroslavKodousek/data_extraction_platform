"""
Prompt Templates for Attribute Extraction
Contains the prompt engineering logic for OpenRouter API calls with JSON Schema.
"""

import json
import os
from typing import List, Dict, Any
from pathlib import Path


def load_prompt_template(filename: str) -> str:
    """
    Load a prompt template from markdown file.

    Args:
        filename: Name of the markdown file in config directory

    Returns:
        Content of the template file
    """
    config_dir = Path(__file__).parent
    template_path = config_dir / filename

    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        # Fallback to inline prompts if files don't exist
        return ""


def load_system_prompt() -> str:
    """Load the system prompt from markdown file."""
    return load_prompt_template('system_prompt.md')


def generate_json_schema(attributes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate JSON Schema from attribute definitions.

    Args:
        attributes: List of attribute definitions

    Returns:
        JSON Schema dictionary
    """
    properties = {}
    required = []

    for attr in attributes:
        attr_name = attr['name']
        data_type = attr.get('data_type', 'string')
        description = attr['description']

        # Map data types to JSON schema types
        type_mapping = {
            'string': 'string',
            'number': 'number',
            'date': 'string',  # Dates as ISO 8601 strings
            'boolean': 'boolean',
            'list': 'array'
        }

        json_type = type_mapping.get(data_type, 'string')

        # Build property schema
        prop_schema = {
            'type': 'object',
            'description': f'Extracted data for {attr_name}',
            'properties': {
                'value': {
                    'type': ['null', json_type] if json_type != 'array' else ['null', 'array'],
                    'description': description
                },
                'confidence': {
                    'type': 'number',
                    'minimum': 0.0,
                    'maximum': 1.0,
                    'description': 'Confidence score for this extraction (0.0 to 1.0)'
                },
                'context': {
                    'type': 'string',
                    'maxLength': 200,
                    'description': 'Surrounding text snippet where the value was found'
                }
            },
            'required': ['value', 'confidence', 'context']
        }

        # Add format for dates
        if data_type == 'date':
            prop_schema['properties']['value']['format'] = 'date-time'
            prop_schema['properties']['value']['description'] += ' (ISO 8601 format: YYYY-MM-DD)'

        # Add items schema for lists
        if data_type == 'list':
            prop_schema['properties']['value']['items'] = {'type': 'string'}
            prop_schema['properties']['value']['description'] += ' (array of strings)'

        # Add examples to schema if provided
        if attr.get('examples'):
            examples = attr['examples']
            if isinstance(examples, list) and examples:
                prop_schema['properties']['value']['examples'] = examples

        properties[attr_name] = prop_schema
        required.append(attr_name)

    # Complete JSON schema
    schema = {
        '$schema': 'http://json-schema.org/draft-07/schema#',
        'type': 'object',
        'title': 'Document Attribute Extraction',
        'description': 'Structured extraction of document attributes',
        'properties': properties,
        'required': required,
        'additionalProperties': False
    }

    return schema


def build_extraction_prompt(
    document_text: str,
    attributes: List[Dict[str, Any]],
    strategy: str = "single-shot"
) -> str:
    """
    Build the extraction prompt with JSON Schema for the OpenRouter API.

    Args:
        document_text: The processed document text/markdown
        attributes: List of attribute definitions
        strategy: 'single-shot' or 'multi-pass'

    Returns:
        Formatted prompt string with JSON Schema
    """

    # Generate JSON Schema
    json_schema = generate_json_schema(attributes)
    schema_json = json.dumps(json_schema, indent=2)

    # Build attribute descriptions with examples
    attributes_descriptions = []
    for attr in attributes:
        desc = f"**{attr['name']}**: {attr['description']}"

        if attr.get('examples'):
            examples = attr['examples']
            if isinstance(examples, list):
                examples_str = ", ".join(f'"{ex}"' for ex in examples[:3])
                desc += f"\n  - Valid examples: {examples_str}"

        if attr.get('negative_examples'):
            neg_examples = attr['negative_examples']
            if isinstance(neg_examples, list):
                neg_examples_str = ", ".join(f'"{ex}"' for ex in neg_examples[:3])
                desc += f"\n  - NOT these: {neg_examples_str}"

        attributes_descriptions.append(desc)

    attributes_text = "\n\n".join(attributes_descriptions)

    # Load prompt template from markdown file
    template = load_prompt_template('extraction_prompt.md')

    if template:
        # Use template file
        prompt = template.format(
            document_text=document_text,
            attributes_text=attributes_text,
            schema_json=schema_json
        )
    else:
        # Fallback to inline prompt
        prompt = f"""You are an expert document data extraction system with high accuracy and attention to detail.

Your task is to extract specific attributes from the document below and return them in a structured JSON format that conforms to the provided JSON Schema.

═══════════════════════════════════════════════════════════════════════════════
DOCUMENT TO ANALYZE:
═══════════════════════════════════════════════════════════════════════════════

{document_text}

═══════════════════════════════════════════════════════════════════════════════
ATTRIBUTES TO EXTRACT:
═══════════════════════════════════════════════════════════════════════════════

{attributes_text}

═══════════════════════════════════════════════════════════════════════════════
JSON SCHEMA (Your response MUST conform to this schema):
═══════════════════════════════════════════════════════════════════════════════

{schema_json}

═══════════════════════════════════════════════════════════════════════════════
EXTRACTION GUIDELINES:
═══════════════════════════════════════════════════════════════════════════════

1. **Accuracy First**: Only extract information that is explicitly stated in the document
2. **Null for Missing**: If an attribute is not found, set "value" to null (not empty string)
3. **Confidence Score**: Rate your confidence from 0.0 to 1.0
   - 1.0 = Absolutely certain, explicit match
   - 0.8-0.9 = Very confident, clear evidence
   - 0.6-0.7 = Moderately confident, reasonable inference
   - 0.4-0.5 = Low confidence, ambiguous
   - < 0.4 = Very uncertain
4. **Context Snippet**: Include the exact surrounding text (max 200 chars) where you found the value
5. **Data Types**: Follow the specified data type for each attribute
6. **Format Dates**: Use ISO 8601 format (YYYY-MM-DD) for dates
7. **Lists**: Return arrays of strings for list-type attributes

═══════════════════════════════════════════════════════════════════════════════
OUTPUT REQUIREMENTS:
═══════════════════════════════════════════════════════════════════════════════

- Return ONLY valid JSON conforming to the schema above
- NO additional text, explanations, or markdown
- NO code blocks or backticks
- Start with {{ and end with }}
- All attribute names must exactly match the schema

═══════════════════════════════════════════════════════════════════════════════

Begin extraction now. Return only the JSON:"""

    return prompt


def build_validation_prompt(
    document_text: str,
    extraction_results: Dict[str, Any],
    attributes: List[Dict[str, Any]]
) -> str:
    """
    Build a validation prompt for multi-pass extraction.

    Args:
        document_text: The processed document text/markdown
        extraction_results: Previous extraction results
        attributes: List of attribute definitions

    Returns:
        Formatted validation prompt string
    """

    # Generate JSON Schema
    json_schema = generate_json_schema(attributes)
    schema_json = json.dumps(json_schema, indent=2)

    # Format previous results
    results_json = json.dumps(extraction_results, indent=2)

    # Load prompt template from markdown file
    template = load_prompt_template('validation_prompt.md')

    if template:
        # Use template file
        prompt = template.format(
            document_text=document_text,
            results_json=results_json,
            schema_json=schema_json
        )
    else:
        # Fallback to inline prompt
        prompt = f"""You are a senior data validation specialist reviewing extracted document data.

Your task is to verify the accuracy of previously extracted attributes and correct any errors.

═══════════════════════════════════════════════════════════════════════════════
ORIGINAL DOCUMENT:
═══════════════════════════════════════════════════════════════════════════════

{document_text}

═══════════════════════════════════════════════════════════════════════════════
PREVIOUS EXTRACTION RESULTS (to validate):
═══════════════════════════════════════════════════════════════════════════════

{results_json}

═══════════════════════════════════════════════════════════════════════════════
JSON SCHEMA (Your corrected response MUST conform to this):
═══════════════════════════════════════════════════════════════════════════════

{schema_json}

═══════════════════════════════════════════════════════════════════════════════
VALIDATION INSTRUCTIONS:
═══════════════════════════════════════════════════════════════════════════════

1. **Verify Accuracy**: Check each extracted value against the original document
2. **Correct Errors**: If any value is incorrect, provide the correct value
3. **Update Confidence**: Adjust confidence scores based on your verification
   - Increase confidence for verified correct values
   - Decrease confidence for uncertain or corrected values
4. **Improve Context**: Enhance context snippets if needed
5. **Complete Missing**: If previous extraction missed a value, add it now

Return the CORRECTED and VERIFIED JSON (not just changes, the complete result):"""

    return prompt


def build_chunk_prompt(
    document_chunk: str,
    chunk_index: int,
    total_chunks: int,
    attributes: List[Dict[str, Any]]
) -> str:
    """
    Build a prompt for processing document chunks.

    Args:
        document_chunk: The chunk of document text
        chunk_index: Current chunk number (0-indexed)
        total_chunks: Total number of chunks
        attributes: List of attribute definitions

    Returns:
        Formatted prompt for chunk processing
    """

    # Generate simplified schema for chunked processing
    json_schema = generate_json_schema(attributes)
    schema_json = json.dumps(json_schema, indent=2)

    # Build attribute list
    attr_list = "\n".join([f"- {attr['name']}: {attr['description']}" for attr in attributes])

    # Load prompt template from markdown file
    template = load_prompt_template('chunk_prompt.md')

    if template:
        # Use template file
        prompt = template.format(
            chunk_index=chunk_index + 1,
            total_chunks=total_chunks,
            document_chunk=document_chunk,
            attr_list=attr_list,
            schema_json=schema_json
        )
    else:
        # Fallback to inline prompt
        prompt = f"""You are processing chunk {chunk_index + 1} of {total_chunks} from a larger document.

Extract any relevant attributes found in THIS chunk only.

═══════════════════════════════════════════════════════════════════════════════
DOCUMENT CHUNK {chunk_index + 1}/{total_chunks}:
═══════════════════════════════════════════════════════════════════════════════

{document_chunk}

═══════════════════════════════════════════════════════════════════════════════
ATTRIBUTES TO FIND:
═══════════════════════════════════════════════════════════════════════════════

{attr_list}

═══════════════════════════════════════════════════════════════════════════════
JSON SCHEMA:
═══════════════════════════════════════════════════════════════════════════════

{schema_json}

═══════════════════════════════════════════════════════════════════════════════
CHUNK PROCESSING RULES:
═══════════════════════════════════════════════════════════════════════════════

1. Only extract attributes found in THIS chunk
2. Set value to null for attributes not in this chunk
3. Include confidence and context for found attributes
4. Return valid JSON conforming to the schema

Return the JSON for this chunk now:"""

    return prompt
