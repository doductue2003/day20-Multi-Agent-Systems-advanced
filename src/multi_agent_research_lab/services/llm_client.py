"""LLM client abstraction.

Production note: agents should depend on this interface instead of importing an SDK directly.
"""

from dataclasses import dataclass
from importlib import import_module

from multi_agent_research_lab.core.config import get_settings


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


class LLMClient:
    """Provider-agnostic LLM client skeleton."""

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a model completion.

        Uses OpenAI when the optional dependency and API key are available. In local lab
        environments without credentials, returns a deterministic response so the full
        workflow remains testable.
        """

        settings = get_settings()
        if settings.openai_api_key:
            try:
                openai_module = import_module("openai")
                client = openai_module.OpenAI(api_key=settings.openai_api_key)
                response = client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.2,
                )
                usage = getattr(response, "usage", None)
                return LLMResponse(
                    content=response.choices[0].message.content or "",
                    input_tokens=getattr(usage, "prompt_tokens", None),
                    output_tokens=getattr(usage, "completion_tokens", None),
                )
            except Exception as exc:  # pragma: no cover - depends on optional provider
                return LLMResponse(
                    content=(
                        "Provider fallback response: the OpenAI call failed, so the lab "
                        f"continued with a deterministic local answer. Error: {exc}"
                    )
                )

        return LLMResponse(content=self._fallback_completion(system_prompt, user_prompt))

    def _fallback_completion(self, system_prompt: str, user_prompt: str) -> str:
        prompt = " ".join(user_prompt.split())
        role_hint = " ".join(system_prompt.lower().split())
        if "writer" in role_hint or "final" in role_hint:
            return (
                "Local fallback synthesis: the available notes indicate that the answer "
                "should separate evidence gathering, analysis, and final communication. "
                f"Query context: {prompt[:500]}"
            )
        if "analyst" in role_hint:
            return (
                "Local fallback analysis: key claims should be checked against cited "
                "sources, weak evidence should be labeled, and trade-offs should be made "
                f"explicit. Query context: {prompt[:500]}"
            )
        return (
            "Local fallback response: no provider key was configured, so this deterministic "
            f"completion summarizes the request for lab execution. Query context: {prompt[:500]}"
        )
