"""
OpenRouter API Client
Handles communication with OpenRouter API for attribute extraction.
"""

import json
import time
from typing import Dict, List, Any, Optional, Tuple
import requests
from openai import OpenAI


class OpenRouterClient:
    """Client for interacting with OpenRouter API."""

    def __init__(self, api_key: str):
        """
        Initialize OpenRouter client.

        Args:
            api_key: OpenRouter API key
        """
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
        self.client = OpenAI(
            base_url=self.base_url,
            api_key=api_key,
        )
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum seconds between requests

    def validate_api_key(self) -> Tuple[bool, str]:
        """
        Validate the API key by making a test request.

        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Try to list models or make a minimal request
            response = requests.get(
                f"{self.base_url}/models",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "https://github.com/your-repo",  # Optional
                    "X-Title": "Document Extraction Platform",  # Optional
                },
                timeout=10
            )

            if response.status_code == 200:
                return True, "API key is valid"
            elif response.status_code == 401:
                return False, "Invalid API key"
            elif response.status_code == 403:
                return False, "API key does not have required permissions"
            else:
                return False, f"Validation failed with status {response.status_code}"

        except requests.exceptions.Timeout:
            return False, "Request timed out. Please check your connection."
        except requests.exceptions.RequestException as e:
            return False, f"Network error: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"

    def extract_attributes(
        self,
        prompt: str,
        model: str,
        temperature: float = 0.1,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Extract attributes using OpenRouter API.

        Args:
            prompt: The extraction prompt
            model: Model identifier
            temperature: Sampling temperature (lower = more deterministic)
            max_retries: Maximum number of retry attempts

        Returns:
            Dictionary containing:
                - success: Boolean indicating success
                - data: Extracted attributes (if successful)
                - error: Error message (if failed)
                - raw_response: Raw API response
                - tokens_used: Token usage statistics
        """
        # Rate limiting
        self._rate_limit()

        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a document analysis expert. Extract information accurately and return only valid JSON."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=temperature,
                    max_tokens=4000,  # Adjust based on needs
                )

                # Extract response
                content = response.choices[0].message.content.strip()

                # Parse JSON from response
                extracted_data = self._parse_json_response(content)

                if extracted_data is None:
                    return {
                        'success': False,
                        'data': None,
                        'error': 'Failed to parse JSON from response',
                        'raw_response': content,
                        'tokens_used': {
                            'prompt': response.usage.prompt_tokens,
                            'completion': response.usage.completion_tokens,
                            'total': response.usage.total_tokens
                        }
                    }

                return {
                    'success': True,
                    'data': extracted_data,
                    'error': None,
                    'raw_response': content,
                    'tokens_used': {
                        'prompt': response.usage.prompt_tokens,
                        'completion': response.usage.completion_tokens,
                        'total': response.usage.total_tokens
                    }
                }

            except json.JSONDecodeError as e:
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                return {
                    'success': False,
                    'data': None,
                    'error': f'JSON parsing error: {str(e)}',
                    'raw_response': None,
                    'tokens_used': None
                }

            except Exception as e:
                error_msg = str(e)

                # Check for specific error types
                if 'rate limit' in error_msg.lower():
                    if attempt < max_retries - 1:
                        wait_time = 2 ** (attempt + 1)
                        time.sleep(wait_time)
                        continue
                    return {
                        'success': False,
                        'data': None,
                        'error': f'Rate limit exceeded. Please try again later.',
                        'raw_response': None,
                        'tokens_used': None
                    }

                elif 'timeout' in error_msg.lower():
                    return {
                        'success': False,
                        'data': None,
                        'error': 'Request timed out. The document may be too large.',
                        'raw_response': None,
                        'tokens_used': None
                    }

                elif 'authentication' in error_msg.lower() or 'api key' in error_msg.lower():
                    return {
                        'success': False,
                        'data': None,
                        'error': 'Authentication failed. Please check your API key.',
                        'raw_response': None,
                        'tokens_used': None
                    }

                else:
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    return {
                        'success': False,
                        'data': None,
                        'error': f'API error: {error_msg}',
                        'raw_response': None,
                        'tokens_used': None
                    }

        return {
            'success': False,
            'data': None,
            'error': f'Failed after {max_retries} attempts',
            'raw_response': None,
            'tokens_used': None
        }

    def extract_with_chunks(
        self,
        prompts: List[str],
        model: str,
        temperature: float = 0.1
    ) -> List[Dict[str, Any]]:
        """
        Process multiple document chunks.

        Args:
            prompts: List of prompts for each chunk
            model: Model identifier
            temperature: Sampling temperature

        Returns:
            List of extraction results for each chunk
        """
        results = []

        for idx, prompt in enumerate(prompts):
            result = self.extract_attributes(prompt, model, temperature)
            results.append(result)

            # If any chunk fails critically, we might want to stop
            if not result['success'] and 'authentication' in result.get('error', '').lower():
                break

        return results

    def _parse_json_response(self, content: str) -> Optional[Dict]:
        """
        Parse JSON from API response, handling various formats.

        Args:
            content: Raw response content

        Returns:
            Parsed JSON dict or None if parsing fails
        """
        # Try direct parsing
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code blocks
        if '```json' in content:
            try:
                json_str = content.split('```json')[1].split('```')[0].strip()
                return json.loads(json_str)
            except (IndexError, json.JSONDecodeError):
                pass

        # Try to extract JSON from code blocks without language
        if '```' in content:
            try:
                json_str = content.split('```')[1].split('```')[0].strip()
                return json.loads(json_str)
            except (IndexError, json.JSONDecodeError):
                pass

        # Try to find JSON object in the text
        try:
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end > start:
                json_str = content[start:end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        return None

    def _rate_limit(self):
        """Implement simple rate limiting."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)

        self.last_request_time = time.time()

    def merge_chunk_results(self, chunk_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merge results from multiple chunks into a single result.

        Args:
            chunk_results: List of extraction results from chunks

        Returns:
            Merged extraction result
        """
        merged_data = {}
        all_successful = all(r.get('success', False) for r in chunk_results)

        total_tokens = {
            'prompt': 0,
            'completion': 0,
            'total': 0
        }

        # Merge data from successful chunks
        for result in chunk_results:
            if result.get('success') and result.get('data'):
                for attr_name, attr_data in result['data'].items():
                    # Keep the result with highest confidence if attribute appears in multiple chunks
                    if attr_name not in merged_data:
                        merged_data[attr_name] = attr_data
                    else:
                        existing_conf = merged_data[attr_name].get('confidence', 0)
                        new_conf = attr_data.get('confidence', 0)
                        if new_conf > existing_conf:
                            merged_data[attr_name] = attr_data

            # Aggregate token usage
            if result.get('tokens_used'):
                for key in total_tokens:
                    total_tokens[key] += result['tokens_used'].get(key, 0)

        return {
            'success': all_successful and len(merged_data) > 0,
            'data': merged_data,
            'error': None if all_successful else 'Some chunks failed to process',
            'raw_response': f'{len(chunk_results)} chunks processed',
            'tokens_used': total_tokens
        }
