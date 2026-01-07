"""
LLM integration for enhanced content generation.
Supports OpenAI-compatible APIs for generating realistic task names and descriptions.

Usage:
    export OPENAI_API_KEY=your-key
    from src.utils.llm import LLMGenerator

    gen = LLMGenerator()
    task_name = gen.generate_task_name("engineering", "sprint", "API")
"""

import os
import logging
from typing import Optional, Dict, Any
from functools import lru_cache

logger = logging.getLogger(__name__)

# Check if OpenAI is available
try:
    import openai

    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.info("OpenAI not installed. Using template-based generation.")


class LLMGenerator:
    """Generates text content using LLM APIs with fallback to templates."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.8,
        max_tokens: int = 100,
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None

        if self.api_key and OPENAI_AVAILABLE:
            self._client = openai.OpenAI(api_key=self.api_key)
            logger.info(f"LLM enabled with model: {model}")
        else:
            logger.info("LLM disabled. Using template-based generation.")

    @property
    def is_enabled(self) -> bool:
        return self._client is not None

    def generate(
        self, prompt: str, temperature: Optional[float] = None
    ) -> Optional[str]:
        """Generate text from a prompt. Returns None if LLM not available."""
        if not self.is_enabled:
            return None

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature or self.temperature,
                max_tokens=self.max_tokens,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"LLM generation failed: {e}")
            return None

    def generate_task_name(
        self,
        department: str,
        project_type: str,
        component: str,
    ) -> Optional[str]:
        """Generate a realistic task name using LLM."""
        prompt = f"""Generate a realistic task name for a {department} team at a B2B SaaS company.
Project Type: {project_type}
Component: {component}

Requirements:
- Be specific and realistic
- Use professional terminology
- 3-7 words total
- No quotes, no explanations

Output: Just the task name."""

        return self.generate(prompt)

    def generate_task_description(
        self,
        task_name: str,
        department: str,
        description_type: str = "short",
    ) -> Optional[str]:
        """Generate a realistic task description using LLM."""
        length_instructions = {
            "empty": "Return an empty string.",
            "short": "Write 1-3 sentences providing context.",
            "detailed": """Write a detailed description with:
**Overview**: Brief context (1-2 sentences)
**Acceptance Criteria**:
- [ ] Criteria 1
- [ ] Criteria 2
- [ ] Criteria 3""",
        }

        prompt = f"""Generate a task description for: "{task_name}"
Department: {department}

{length_instructions.get(description_type, length_instructions["short"])}

Output: Just the description, no explanations."""

        return self.generate(prompt)

    def generate_comment(
        self,
        task_name: str,
        comment_type: str = "status_update",
    ) -> Optional[str]:
        """Generate a realistic task comment using LLM."""
        prompt = f"""Generate a professional comment for task: "{task_name}"
Comment type: {comment_type}

Requirements:
- Professional but conversational
- 1-3 sentences
- Realistic workplace communication

Output: Just the comment text."""

        return self.generate(prompt, temperature=0.9)


# Global instance for convenience
_default_generator: Optional[LLMGenerator] = None


def get_llm_generator() -> LLMGenerator:
    """Get or create the default LLM generator."""
    global _default_generator
    if _default_generator is None:
        _default_generator = LLMGenerator()
    return _default_generator


def generate_with_llm(
    prompt: str,
    fallback: str = "",
    temperature: float = 0.8,
) -> str:
    """Generate text with LLM, falling back to provided default."""
    gen = get_llm_generator()
    result = gen.generate(prompt, temperature=temperature)
    return result if result else fallback
