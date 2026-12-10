import logging

from google import genai
from google.genai import types

from app.core.config import get_settings
from app.services.word_count import MAX_ANALYSIS_WORDS, count_words, enforce_word_cap

logger = logging.getLogger(__name__)


class GeminiServiceError(Exception):
    """Raised when the Gemini API cannot produce an analysis."""

    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class GeminiAnalyzerService:
    """Wrapper around Google Gemini (`gemini-1.5-flash`) with strict 100-word cap enforcement."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        self.api_key = (api_key if api_key is not None else settings.gemini_api_key).strip()
        self.model = model or settings.gemini_model

    def _get_client(self) -> genai.Client:
        if not self.api_key:
            raise GeminiServiceError(
                "Gemini API key is not configured on the server.",
                status_code=503,
            )
        return genai.Client(api_key=self.api_key)

    @staticmethod
    def build_prompt(texts: list[str]) -> str:
        sections = [f"Text {idx + 1}:\n{text.strip()}" for idx, text in enumerate(texts)]
        joined = "\n\n".join(sections)
        return (
            "You are an expert text analyst. Read all 10 texts below and produce ONE unified analysis "
            "covering:\n"
            "1. Recurring themes across the texts\n"
            "2. Overall tone and style\n"
            "3. Key takeaways\n\n"
            "Strict formatting rules:\n"
            "- Write a single cohesive analysis (not 10 separate summaries).\n"
            "- Keep your response between 70 and 95 words (strictly under 100 words).\n"
            "- Do not use markdown headings or bullet lists if they push the length over 95 words.\n\n"
            f"{joined}"
        )

    @staticmethod
    def build_condense_prompt(draft_analysis: str) -> str:
        return (
            f"Rewrite and condense the following analysis so it is strictly at most {MAX_ANALYSIS_WORDS - 10} words "
            "(never exceeding 100 words). Preserve the core themes, overall tone, and key takeaways in clear prose:\n\n"
            f"{draft_analysis}"
        )

    def _call_gemini(self, prompt: str) -> str:
        client = self._get_client()
        try:
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.4,
                    max_output_tokens=220,
                ),
            )
        except Exception as exc:
            logger.exception("Gemini API call failed: %s", exc)
            raise GeminiServiceError(
                "AI analysis service failed to respond. Please try again shortly.",
                status_code=502,
            ) from exc

        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise GeminiServiceError(
                "AI analysis service returned an empty response.",
                status_code=502,
            )
        return text.strip()

    def analyze_texts(self, texts: list[str]) -> str:
        """Send 10 texts to Gemini and guarantee a <= 100-word analysis."""
        prompt = self.build_prompt(texts)
        analysis = self._call_gemini(prompt)

        # Retry once with a condensation prompt if Gemini exceeded the 100-word cap
        if count_words(analysis) > MAX_ANALYSIS_WORDS:
            logger.info(
                "Gemini response exceeded %d words (%d words); retrying with condensation prompt.",
                MAX_ANALYSIS_WORDS,
                count_words(analysis),
            )
            try:
                retried = self._call_gemini(self.build_condense_prompt(analysis))
                if retried.strip():
                    analysis = retried
            except GeminiServiceError:
                # Fall back to deterministic truncation of the initial valid response
                logger.warning("Condensation retry failed; applying deterministic word-cap truncation.")

        # Enforce the 100-word cap in code regardless of model compliance
        capped = enforce_word_cap(analysis, max_words=MAX_ANALYSIS_WORDS)
        if not capped:
            raise GeminiServiceError("AI analysis produced no usable output.", status_code=502)
        return capped
