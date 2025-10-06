# Document Attribute Extraction Prompt Template

## Document Analysis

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

Begin extraction now. Return only the JSON:
