import hashlib
import re

REQUIRED_TEXT_COUNT = 10
MIN_TEXT_WORDS = 150
MAX_TEXT_WORDS = 250
MAX_ANALYSIS_WORDS = 100


def count_words(text: str) -> int:
    """Count whitespace-delimited words in a text string."""
    if not text:
        return 0
    return len(text.strip().split())


def normalize_text(text: str) -> str:
    """Collapse excessive whitespace while preserving readable spacing."""
    return re.sub(r"\s+", " ", text).strip()


def compute_content_hash(texts: list[str]) -> str:
    """Compute a deterministic SHA-256 hex digest for 10 normalized texts."""
    normalized = "\n---\n".join(normalize_text(item) for item in texts)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def enforce_word_cap(text: str, max_words: int = MAX_ANALYSIS_WORDS) -> str:
    """Guarantee that the returned analysis contains at most `max_words` words.

    Prefers cutting at a natural sentence boundary within the word budget;
    falls back to hard word truncation with clean punctuation if needed.
    """
    cleaned = normalize_text(text)
    if not cleaned:
        return ""

    words = cleaned.split()
    if len(words) <= max_words:
        return cleaned

    capped_words = words[:max_words]
    candidate = " ".join(capped_words)

    # Prefer ending on the last complete sentence if it preserves at least half the budget
    sentence_matches = list(re.finditer(r"[.!?](?=\s|$)", candidate))
    if sentence_matches:
        last_end = sentence_matches[-1].end()
        sentence_cut = candidate[:last_end].strip()
        if count_words(sentence_cut) >= max(1, max_words // 2):
            return sentence_cut

    # Hard truncate to max_words while keeping word count <= max_words
    last_word = capped_words[-1].rstrip(",;:-")
    if not last_word:
        capped_words = capped_words[:-1]
    else:
        capped_words[-1] = last_word if last_word.endswith((".", "!", "?")) else f"{last_word}..."

    result = " ".join(capped_words).strip()
    # Final safety guard
    final_words = result.split()
    if len(final_words) > max_words:
        result = " ".join(final_words[:max_words])
    return result
