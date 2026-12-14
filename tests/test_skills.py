import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.skills import extract_skills, extract_keywords, weak_sections, detect_sections


def test_extract_common_skills():
    text = "I use Python, FastAPI, Docker, Kubernetes, AWS and Kafka daily."
    skills = extract_skills(text)
    for s in ("python", "fastapi", "docker", "kubernetes", "aws", "kafka"):
        assert s in skills


def test_extract_aliases():
    text = "Experience with k8s, postgres, and scikit learn models."
    skills = extract_skills(text)
    assert "kubernetes" in skills
    assert "postgresql" in skills
    assert "scikit-learn" in skills


def test_keywords_prefer_content_words():
    text = "The engineer built scalable microservices and reduced latency for payments."
    kws = extract_keywords(text, top_n=10)
    assert "the" not in kws
    assert any(w in kws for w in ("microservices", "latency", "payments", "scalable"))


def test_detect_sections():
    text = "Summary\n...\nExperience\n...\nSkills\nPython\nEducation\nB.S."
    secs = detect_sections(text)
    assert secs["summary"] and secs["experience"] and secs["skills"] and secs["education"]


def test_weak_sections_on_thin_resume():
    flags = weak_sections("I code sometimes.", [])
    assert flags
