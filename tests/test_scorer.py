import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.scorer import score_match


STRONG_RESUME = """
Summary
Backend engineer with 5 years building APIs.

Experience
- Built FastAPI services on AWS with Docker and Kubernetes
- Designed Kafka pipelines and PostgreSQL schemas
- Wrote unit testing with pytest and CI/CD with GitHub Actions
- Improved REST API latency and monitoring with Prometheus

Skills
Python, FastAPI, AWS, Docker, Kubernetes, Kafka, PostgreSQL, Git, Linux

Projects
- Event-driven order service using microservices and Redis

Education
B.S. Computer Science, 2018
"""

STRONG_JOB = """
We need a Python Backend Engineer experienced with FastAPI, AWS, Docker,
Kubernetes, Kafka, PostgreSQL, REST APIs, microservices, CI/CD, unit testing,
and monitoring. Linux and Git required.
"""

WEAK_RESUME = """
Summary
Retail associate who enjoys customer service and Excel spreadsheets.

Experience
- Helped customers on the floor
- Managed inventory counts

Education
High school diploma
"""


def test_strong_pair_scores_high():
    result = score_match(STRONG_RESUME, STRONG_JOB)
    assert result.overall >= 70
    assert "python" in result.matched_skills
    assert result.label in {"Strong match", "Good match"}


def test_weak_pair_scores_low():
    result = score_match(WEAK_RESUME, STRONG_JOB)
    assert result.overall < 40
    assert "python" in result.missing_skills
    assert result.missing_skills


def test_identical_texts_not_crash():
    text = STRONG_JOB * 2
    result = score_match(text, text)
    assert 0 <= result.overall <= 100


def test_suggestions_mention_gaps():
    result = score_match(WEAK_RESUME, STRONG_JOB)
    assert result.suggestions
    blob = " ".join(result.suggestions).lower()
    assert "missing" in blob or "python" in blob or "skill" in blob


def test_score_components_in_range():
    result = score_match(STRONG_RESUME, STRONG_JOB)
    assert 0 <= result.skill_score <= 100
    assert 0 <= result.keyword_score <= 100
    assert 0 <= result.text_score <= 100
