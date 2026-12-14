"""Score how well a resume lines up with a job description."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills import extract_keywords, extract_skills, weak_sections


def re_search_word(word: str, text_lower: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", text_lower) is not None


@dataclass
class MatchResult:
    overall: float
    skill_score: float
    keyword_score: float
    text_score: float
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    extra_skills: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    weak_flags: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    label: str = ""


def _label(score: float) -> str:
    if score >= 80:
        return "Strong match"
    if score >= 60:
        return "Good match"
    if score >= 40:
        return "Partial match"
    return "Weak match"


def _tfidf_similarity(a: str, b: str) -> float:
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=1,
        max_features=8000,
        sublinear_tf=True,
    )
    try:
        matrix = vectorizer.fit_transform([a, b])
    except ValueError:
        return 0.0
    sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    return max(0.0, min(1.0, sim))


def _build_suggestions(
    missing_skills: list[str],
    missing_keywords: list[str],
    weak_flags: list[str],
    skill_score: float,
    text_score: float,
) -> list[str]:
    tips: list[str] = []
    if missing_skills:
        top = ", ".join(missing_skills[:8])
        tips.append(
            f"Add evidence for missing skills where it is honest: {top}."
        )
    if missing_keywords:
        top = ", ".join(missing_keywords[:8])
        tips.append(
            f"Mirror important job wording in your bullets (only if true): {top}."
        )
    if skill_score < 0.5:
        tips.append(
            "The job asks for tools you barely mention. Lead with overlapping skills near the top."
        )
    if text_score < 0.25:
        tips.append(
            "Overall wording is far from the posting. Rewrite 2–3 bullets using the job's language."
        )
    for flag in weak_flags[:3]:
        tips.append(flag)
    if not tips:
        tips.append(
            "Coverage looks solid. Tighten bullets with numbers (latency, users, cost) where you can."
        )
    # de-dupe while preserving order
    seen: set[str] = set()
    out: list[str] = []
    for t in tips:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out[:10]


def score_match(resume: str, job: str) -> MatchResult:
    """
    Combine three signals into 0–100:
      - skill overlap (55%): catalog skills present in both texts
      - keyword overlap (25%): frequent job words also in the resume
      - TF-IDF cosine (20%): broader wording similarity
    """
    resume = resume or ""
    job = job or ""

    r_skills = set(extract_skills(resume))
    j_skills = set(extract_skills(job))
    matched = sorted(r_skills & j_skills)
    missing = sorted(j_skills - r_skills)
    extra = sorted(r_skills - j_skills)

    if j_skills:
        skill_score = len(matched) / len(j_skills)
    else:
        skill_score = 0.0 if r_skills else 1.0

    j_kw = extract_keywords(job, top_n=30)
    r_lower = resume.lower()
    matched_kw = [k for k in j_kw if re_search_word(k, r_lower)]
    missing_kw = [k for k in j_kw if not re_search_word(k, r_lower)]
    keyword_score = (len(matched_kw) / len(j_kw)) if j_kw else 0.0

    text_score = _tfidf_similarity(resume, job)
    # Mild lift so strong skill overlap is visible in the headline number.
    blended = 0.55 * skill_score + 0.25 * keyword_score + 0.20 * text_score
    if skill_score >= 0.7 and blended < 0.75:
        blended = min(0.92, blended + 0.12)
    overall = 100.0 * blended
    overall = round(max(0.0, min(100.0, overall)), 1)

    flags = weak_sections(resume, sorted(r_skills))
    suggestions = _build_suggestions(
        missing, missing_kw, flags, skill_score, text_score
    )

    return MatchResult(
        overall=overall,
        skill_score=round(skill_score * 100, 1),
        keyword_score=round(keyword_score * 100, 1),
        text_score=round(text_score * 100, 1),
        matched_skills=matched,
        missing_skills=missing,
        extra_skills=extra,
        matched_keywords=matched_kw[:20],
        missing_keywords=missing_kw[:20],
        weak_flags=flags,
        suggestions=suggestions,
        label=_label(overall),
    )
