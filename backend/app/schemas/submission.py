from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.services.word_count import (
    MAX_TEXT_WORDS,
    MIN_TEXT_WORDS,
    REQUIRED_TEXT_COUNT,
    count_words,
)


class SubmissionCreateRequest(BaseModel):
    """Request payload containing exactly 10 texts (150-250 words each)."""

    texts: list[str] = Field(
        ...,
        min_length=REQUIRED_TEXT_COUNT,
        max_length=REQUIRED_TEXT_COUNT,
        description=(
            f"Exactly {REQUIRED_TEXT_COUNT} text entries, each between "
            f"{MIN_TEXT_WORDS} and {MAX_TEXT_WORDS} words."
        ),
    )

    @field_validator("texts")
    @classmethod
    def validate_texts_non_empty(cls, values: list[str]) -> list[str]:
        if len(values) != REQUIRED_TEXT_COUNT:
            raise ValueError(f"Exactly {REQUIRED_TEXT_COUNT} texts are required.")
        cleaned: list[str] = []
        for idx, item in enumerate(values, start=1):
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"Text {idx} must be a non-empty string.")
            cleaned.append(item.strip())
        return cleaned


def validate_submission_word_counts(texts: list[str]) -> list[dict[str, int | str]]:
    """Return a list of per-box word count errors if any text is outside [150, 250]."""
    errors: list[dict[str, int | str]] = []
    for idx, text in enumerate(texts, start=1):
        wc = count_words(text)
        if wc < MIN_TEXT_WORDS or wc > MAX_TEXT_WORDS:
            errors.append(
                {
                    "box": idx,
                    "word_count": wc,
                    "message": (
                        f"Text {idx} has {wc} words; must be between "
                        f"{MIN_TEXT_WORDS} and {MAX_TEXT_WORDS} words."
                    ),
                }
            )
    return errors


class SubmissionResponse(BaseModel):
    """Stored submission record with Gemini analysis."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    user_id: int = Field(..., examples=[1])
    texts: list[str]
    analysis: str = Field(..., description="Unified analysis capped at <= 100 words.")
    analysis_word_count: int = Field(..., ge=1, le=100, examples=[88])
    cached: bool = Field(
        default=False,
        description="True if analysis was served from an identical previous submission.",
    )
    created_at: datetime


class PaginatedSubmissionsResponse(BaseModel):
    """Paginated list of user submissions."""

    items: list[SubmissionResponse]
    total: int = Field(..., ge=0, examples=[12])
    page: int = Field(..., ge=1, examples=[1])
    page_size: int = Field(..., ge=1, le=50, examples=[10])
    total_pages: int = Field(..., ge=0, examples=[2])
