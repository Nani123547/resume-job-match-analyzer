"""Resume-to-job matching: parse text, extract skills, score fit."""

from .parser import extract_text, validate_text
from .skills import extract_skills, SKILL_CATALOG
from .scorer import score_match, MatchResult

__all__ = [
    "extract_text",
    "validate_text",
    "extract_skills",
    "SKILL_CATALOG",
    "score_match",
    "MatchResult",
]
