import math

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.models.submission import Submission
from app.models.user import User
from app.schemas.auth import ErrorResponse, ValidationErrorResponse
from app.schemas.submission import (
    PaginatedSubmissionsResponse,
    SubmissionCreateRequest,
    SubmissionResponse,
    validate_submission_word_counts,
)
from app.services.gemini import GeminiAnalyzerService, GeminiServiceError
from app.services.word_count import compute_content_hash, count_words

router = APIRouter(prefix="/api/submissions", tags=["Submissions"])


def get_gemini_service() -> GeminiAnalyzerService:
    """Dependency provider for GeminiAnalyzerService (overridable in tests)."""
    return GeminiAnalyzerService()


def _to_submission_response(submission: Submission, *, cached: bool = False) -> SubmissionResponse:
    return SubmissionResponse(
        id=submission.id,
        user_id=submission.user_id,
        texts=submission.texts,
        analysis=submission.analysis,
        analysis_word_count=count_words(submission.analysis),
        cached=cached,
        created_at=submission.created_at,
    )


@router.post(
    "",
    response_model=SubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit 10 texts for unified Gemini analysis",
    description=(
        "Validates that all 10 texts are between 150 and 250 words each, checks cache for an identical "
        "previous submission, otherwise sends them combined to Google Gemini (`gemini-1.5-flash`) for "
        "a single analysis (themes, tone, key takeaways), enforces a strict <= 100-word cap in code, "
        "and stores the submission in PostgreSQL."
    ),
    responses={
        400: {"model": ErrorResponse, "description": "One or more texts outside 150-250 word range"},
        401: {"model": ErrorResponse, "description": "Missing or invalid JWT bearer token"},
        422: {"model": ValidationErrorResponse, "description": "Request schema validation failed (e.g. not exactly 10 texts)"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        502: {"model": ErrorResponse, "description": "Gemini API error"},
        503: {"model": ErrorResponse, "description": "Gemini API key not configured"},
    },
)
@limiter.limit(lambda: get_settings().submission_rate_limit)
def create_submission(
    request: Request,
    payload: SubmissionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    gemini_service: GeminiAnalyzerService = Depends(get_gemini_service),
) -> SubmissionResponse:
    word_errors = validate_submission_word_counts(payload.texts)
    if word_errors:
        summary = "; ".join(str(err["message"]) for err in word_errors[:3])
        if len(word_errors) > 3:
            summary += f" (+{len(word_errors) - 3} more)"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Word count validation failed: {summary}",
        )

    content_hash = compute_content_hash(payload.texts)

    # Cache hit: reuse existing analysis for identical 10-text submissions
    cached_submission = (
        db.query(Submission)
        .filter(Submission.content_hash == content_hash)
        .order_by(Submission.id.desc())
        .first()
    )

    if cached_submission is not None:
        analysis = cached_submission.analysis
        is_cached = True
    else:
        try:
            analysis = gemini_service.analyze_texts(payload.texts)
        except GeminiServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
        is_cached = False

    submission = Submission(
        user_id=current_user.id,
        texts=payload.texts,
        content_hash=content_hash,
        analysis=analysis,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    return _to_submission_response(submission, cached=is_cached)


@router.get(
    "",
    response_model=PaginatedSubmissionsResponse,
    status_code=status.HTTP_200_OK,
    summary="List authenticated user's past submissions (paginated)",
    description="Returns paginated past submissions and Gemini analyses belonging to the logged-in user, newest first.",
    responses={
        401: {"model": ErrorResponse, "description": "Missing or invalid JWT bearer token"},
        422: {"model": ValidationErrorResponse, "description": "Invalid pagination parameters"},
    },
)
def list_submissions(
    page: int = Query(default=1, ge=1, description="1-based page number"),
    page_size: int = Query(default=10, ge=1, le=50, description="Items per page (1-50)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedSubmissionsResponse:
    total: int = (
        db.query(func.count(Submission.id))
        .filter(Submission.user_id == current_user.id)
        .scalar()
        or 0
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0
    offset = (page - 1) * page_size

    rows = (
        db.query(Submission)
        .filter(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc(), Submission.id.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

    return PaginatedSubmissionsResponse(
        items=[_to_submission_response(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/{submission_id}",
    response_model=SubmissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a single submission by ID",
    description="Fetches a specific submission owned by the authenticated user.",
    responses={
        401: {"model": ErrorResponse, "description": "Missing or invalid JWT bearer token"},
        403: {"model": ErrorResponse, "description": "Submission belongs to another user"},
        404: {"model": ErrorResponse, "description": "Submission not found"},
        422: {"model": ValidationErrorResponse, "description": "Invalid submission ID"},
    },
)
def get_submission(
    submission_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubmissionResponse:
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if submission is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found.",
        )
    if submission.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this submission.",
        )
    return _to_submission_response(submission)
