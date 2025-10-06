"""
OpenRouter Model Configuration
Contains predefined model options and configurations.
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class ModelConfig:
    """Configuration for an OpenRouter model."""
    id: str
    name: str
    context_window: int
    cost_per_1k_input: float  # USD
    cost_per_1k_output: float  # USD
    description: str
    is_free: bool = False


# Top 20 models based on OpenRouter popularity and performance
PREDEFINED_MODELS: List[ModelConfig] = [
    ModelConfig(
        id="x-ai/grok-code-fast-1",
        name="Grok Code Fast 1",
        context_window=131072,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="X.AI's fast coding model with 1.05T tokens processed",
        is_free=False
    ),
    ModelConfig(
        id="x-ai/grok-4-fast",
        name="Grok 4 Fast (free)",
        context_window=131072,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="Free tier Grok 4 - fast and capable",
        is_free=True
    ),
    ModelConfig(
        id="google/gemini-2.5-flash",
        name="Gemini 2.5 Flash",
        context_window=1000000,
        cost_per_1k_input=0.00001,
        cost_per_1k_output=0.00005,
        description="Latest Gemini Flash model - ultra-fast and efficient",
        is_free=False
    ),
    ModelConfig(
        id="anthropic/claude-sonnet-4",
        name="Claude Sonnet 4",
        context_window=200000,
        cost_per_1k_input=0.003,
        cost_per_1k_output=0.015,
        description="Claude Sonnet 4 - powerful and balanced",
        is_free=False
    ),
    ModelConfig(
        id="anthropic/claude-sonnet-4.5",
        name="Claude Sonnet 4.5",
        context_window=200000,
        cost_per_1k_input=0.003,
        cost_per_1k_output=0.015,
        description="Latest Claude Sonnet - newest and most capable",
        is_free=False
    ),
    ModelConfig(
        id="deepseek/deepseek-v3.1",
        name="DeepSeek V3.1 (free)",
        context_window=64000,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        description="Free DeepSeek model - great for coding and reasoning",
        is_free=True
    ),
    ModelConfig(
        id="openai/gpt-4.1-mini",
        name="GPT-4.1 Mini",
        context_window=128000,
        cost_per_1k_input=0.00015,
        cost_per_1k_output=0.0006,
        description="Latest GPT-4 Mini - cost-effective and fast",
        is_free=False
    ),
    ModelConfig(
        id="google/gemini-2.0-flash",
        name="Gemini 2.0 Flash",
        context_window=1000000,
        cost_per_1k_input=0.00001,
        cost_per_1k_output=0.00005,
        description="Gemini 2.0 Flash - massive context window",
        is_free=False
    ),
    ModelConfig(
        id="google/gemini-2.5-flash-lite",
        name="Gemini 2.5 Flash Lite",
        context_window=1000000,
        cost_per_1k_input=0.000005,
        cost_per_1k_output=0.000025,
        description="Lightweight Gemini - extremely economical",
        is_free=False
    ),
    ModelConfig(
        id="google/gemini-2.5-pro",
        name="Gemini 2.5 Pro",
        context_window=2000000,
        cost_per_1k_input=0.00125,
        cost_per_1k_output=0.005,
        description="Most capable Gemini - 2M token context",
        is_free=False
    ),
    ModelConfig(
        id="deepseek/deepseek-v3-0324",
        name="DeepSeek V3 0324",
        context_window=64000,
        cost_per_1k_input=0.00014,
        cost_per_1k_output=0.00028,
        description="DeepSeek V3 March release - cost-effective",
        is_free=False
    ),
    ModelConfig(
        id="x-ai/grok-4-fast-paid",
        name="Grok 4 Fast",
        context_window=131072,
        cost_per_1k_input=0.005,
        cost_per_1k_output=0.015,
        description="Paid tier Grok 4 - enhanced performance",
        is_free=False
    ),
    ModelConfig(
        id="google/gemma-3-12b",
        name="Gemma 3 12B",
        context_window=8192,
        cost_per_1k_input=0.00001,
        cost_per_1k_output=0.00002,
        description="Google's open-source model - lightweight",
        is_free=False
    ),
    ModelConfig(
        id="anthropic/claude-3.7-sonnet",
        name="Claude 3.7 Sonnet",
        context_window=200000,
        cost_per_1k_input=0.003,
        cost_per_1k_output=0.015,
        description="Claude 3.7 - reliable and capable",
        is_free=False
    ),
    ModelConfig(
        id="z-ai/glm-4.6",
        name="GLM 4.6",
        context_window=128000,
        cost_per_1k_input=0.0001,
        cost_per_1k_output=0.0002,
        description="Z-AI's GLM 4.6 - newest release",
        is_free=False
    ),
    ModelConfig(
        id="openai/gpt-5",
        name="GPT-5",
        context_window=128000,
        cost_per_1k_input=0.01,
        cost_per_1k_output=0.03,
        description="Latest GPT-5 - most advanced OpenAI model",
        is_free=False
    ),
    ModelConfig(
        id="openai/gpt-oss-20b",
        name="GPT-OSS-20B",
        context_window=8192,
        cost_per_1k_input=0.00001,
        cost_per_1k_output=0.00002,
        description="OpenAI's open-source 20B model",
        is_free=False
    ),
    ModelConfig(
        id="openai/gpt-oss-120b",
        name="GPT-OSS-120B",
        context_window=8192,
        cost_per_1k_input=0.0001,
        cost_per_1k_output=0.0002,
        description="OpenAI's open-source 120B model",
        is_free=False
    ),
    ModelConfig(
        id="openai/gpt-4o-mini",
        name="GPT-4o Mini",
        context_window=128000,
        cost_per_1k_input=0.00015,
        cost_per_1k_output=0.0006,
        description="Most popular mini model - great balance",
        is_free=False
    ),
    ModelConfig(
        id="meta-llama/llama-3.1-8b-instruct",
        name="Llama 3.1 8B Instruct",
        context_window=128000,
        cost_per_1k_input=0.00002,
        cost_per_1k_output=0.00002,
        description="Meta's efficient 8B model - very affordable",
        is_free=False
    ),
]


def get_model_by_id(model_id: str) -> ModelConfig | None:
    """Get model configuration by ID."""
    for model in PREDEFINED_MODELS:
        if model.id == model_id:
            return model
    return None


def get_model_options() -> Dict[str, str]:
    """Get model options for dropdown (ID -> Display Name)."""
    options = {}
    for model in PREDEFINED_MODELS:
        label = f"{model.name}"
        if model.is_free:
            label += " 🆓"
        label += f" - {model.description}"
        options[model.id] = label
    return options


def get_free_models() -> List[ModelConfig]:
    """Get list of free models."""
    return [model for model in PREDEFINED_MODELS if model.is_free]


def get_recommended_models() -> List[ModelConfig]:
    """Get recommended models for document extraction."""
    recommended_ids = [
        "anthropic/claude-sonnet-4.5",
        "google/gemini-2.5-flash",
        "openai/gpt-4.1-mini",
        "deepseek/deepseek-v3.1",
        "x-ai/grok-4-fast"
    ]
    return [model for model in PREDEFINED_MODELS if model.id in recommended_ids]


def estimate_cost(model_id: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost for a given model and token counts."""
    model = get_model_by_id(model_id)
    if not model:
        return 0.0

    input_cost = (input_tokens / 1000) * model.cost_per_1k_input
    output_cost = (output_tokens / 1000) * model.cost_per_1k_output
    return input_cost + output_cost
