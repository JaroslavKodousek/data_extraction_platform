# Chunk Processing Prompt

## Chunk Processing Task

You are processing chunk {chunk_index} of {total_chunks} from a larger document.

Extract any relevant attributes found in THIS chunk only.

═══════════════════════════════════════════════════════════════════════════════
DOCUMENT CHUNK {chunk_index}/{total_chunks}:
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

Return the JSON for this chunk now:
