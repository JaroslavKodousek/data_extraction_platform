# Validation Prompt for Multi-Pass Extraction

## Validation Task

You are a senior data validation specialist reviewing extracted document data.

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

Return the CORRECTED and VERIFIED JSON (not just changes, the complete result):
