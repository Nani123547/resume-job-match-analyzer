"""Skill and keyword extraction using a curated catalog plus light NLP."""

from __future__ import annotations

import re
from collections import Counter

# Canonical skill -> aliases (lowercase). Keep focused on common tech roles.
SKILL_CATALOG: dict[str, list[str]] = {
    "python": ["python", "python3"],
    "java": ["java"],
    "javascript": ["javascript", "ecmascript"],
    "typescript": ["typescript"],
    "go": ["golang"],
    "rust": ["rust"],
    "c++": ["c++", "cpp", "c plus plus"],
    "c#": ["c#", "csharp", "c sharp"],
    "sql": ["sql", "t-sql", "pl/sql", "plsql"],
    "fastapi": ["fastapi", "fast api"],
    "django": ["django"],
    "flask": ["flask"],
    "spring": ["spring boot", "spring framework"],
    "react": ["react.js", "reactjs", " react "],
    "angular": ["angular"],
    "vue": ["vue.js", "vuejs"],
    "node.js": ["node.js", "nodejs"],
    "express": ["express.js", "express"],
    "aws": ["aws", "amazon web services"],
    "azure": ["microsoft azure", "azure"],
    "gcp": ["google cloud platform", "google cloud", "gcp"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "terraform": ["terraform"],
    "kafka": ["apache kafka", "kafka"],
    "rabbitmq": ["rabbitmq"],
    "redis": ["redis"],
    "postgresql": ["postgresql", "postgres"],
    "mysql": ["mysql"],
    "mongodb": ["mongodb", "mongo"],
    "elasticsearch": ["elasticsearch", "elastic search"],
    "spark": ["apache spark", "pyspark", "spark"],
    "hadoop": ["hadoop"],
    "airflow": ["apache airflow", "airflow"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "llm": ["large language models", "large language model", "llms", "llm"],
    "genai": ["generative ai", "genai", "gen ai"],
    "rag": ["retrieval augmented generation", "rag"],
    "langchain": ["langchain"],
    "openai": ["openai"],
    "rest api": ["rest apis", "rest api", "restful"],
    "graphql": ["graphql"],
    "microservices": ["microservices", "micro-services", "microservice"],
    "ci/cd": ["continuous integration", "continuous delivery", "ci/cd", "cicd"],
    "git": ["github", "gitlab", "bitbucket", "git"],
    "linux": ["linux", "unix"],
    "bash": ["shell scripting", "shell script", "bash"],
    "agile": ["agile", "scrum", "kanban"],
    "unit testing": ["unit testing", "unit tests", "pytest", "junit"],
    "system design": ["system design", "distributed systems"],
    "data structures": ["data structures", "algorithms"],
    "etl": ["data pipelines", "data pipeline", "etl", "elt"],
    "api design": ["api design", "api development"],
    "security": ["authentication", "authorization", "oauth", "jwt"],
    "monitoring": ["observability", "prometheus", "grafana", "monitoring"],
    "html": ["html5", "html"],
    "css": ["css3", "css"],
    "tailwind": ["tailwindcss", "tailwind"],
    "next.js": ["next.js", "nextjs"],
    "tableau": ["tableau"],
    "power bi": ["power bi", "powerbi"],
    "excel": ["microsoft excel", "excel"],
    "communication": ["written communication", "stakeholder management"],
    "leadership": ["team lead", "mentoring", "leadership"],
    "problem solving": ["problem solving", "troubleshooting"],
}

SECTION_HINTS = {
    "experience": re.compile(
        r"\b(experience|work history|employment|professional experience)\b", re.I
    ),
    "skills": re.compile(r"\b(skills|technical skills|technologies|tech stack)\b", re.I),
    "education": re.compile(r"\b(education|academic|degree|university|college)\b", re.I),
    "projects": re.compile(r"\b(projects|personal projects|side projects)\b", re.I),
    "summary": re.compile(r"\b(summary|profile|objective|about me)\b", re.I),
}

_TOKEN = re.compile(r"[a-z0-9][a-z0-9+.#/-]*", re.I)
_WORD = re.compile(r"[a-z]{3,}", re.I)


def _haystack(text: str) -> str:
    return " " + re.sub(r"\s+", " ", text.lower()) + " "


def extract_skills(text: str) -> list[str]:
    """Return sorted list of catalog skills found in text."""
    hay = _haystack(text)
    found: list[str] = []
    for skill, aliases in SKILL_CATALOG.items():
        for alias in aliases:
            a = alias.lower().strip()
            # Always use token-ish boundaries so "java" does not hit "javascript".
            pattern = rf"(?<![a-z0-9]){re.escape(a)}(?![a-z0-9])"
            if re.search(pattern, hay):
                found.append(skill)
                break
    return sorted(set(found))


def extract_keywords(text: str, top_n: int = 40) -> list[str]:
    """Simple content words not already treated as stop-ish noise."""
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "have", "has",
        "are", "was", "were", "will", "can", "our", "your", "you", "they",
        "their", "been", "being", "into", "about", "over", "under", "than",
        "then", "also", "such", "using", "used", "use", "work", "working",
        "team", "years", "year", "role", "roles", "job", "ability", "strong",
        "including", "include", "across", "within", "well", "etc", "etcetera",
        "requirements", "required", "prefer", "preferred", "must", "should",
        "experience", "responsible", "responsibilities", "looking", "candidate",
    }
    counts: Counter[str] = Counter()
    for m in _WORD.finditer(text.lower()):
        w = m.group(0)
        if w in stop or len(w) < 3:
            continue
        counts[w] += 1
    return [w for w, _ in counts.most_common(top_n)]


def detect_sections(text: str) -> dict[str, bool]:
    return {name: bool(pat.search(text)) for name, pat in SECTION_HINTS.items()}


def weak_sections(text: str, resume_skills: list[str]) -> list[str]:
    """Heuristic flags for thin resume areas."""
    flags: list[str] = []
    sections = detect_sections(text)
    lower = text.lower()
    words = len(_WORD.findall(text))

    if words < 120:
        flags.append("Resume looks very short overall — add more concrete detail.")
    if not sections.get("experience"):
        flags.append("No clear Experience section heading found.")
    if not sections.get("skills") and len(resume_skills) < 5:
        flags.append("Skills section is weak or missing — list tools and technologies.")
    if not sections.get("education"):
        flags.append("Education section not detected.")
    if not sections.get("projects") and "project" not in lower:
        flags.append("No projects called out — a short project list helps.")
    if not re.search(r"\b\d+(\+| plus)?\s+(years?|yrs?)\b", lower):
        if not re.search(r"\b(19|20)\d{2}\b", text):
            flags.append("Few dates or years of experience mentioned.")
    bullets = len(re.findall(r"(?m)^\s*[-*•]", text))
    if bullets < 3:
        flags.append("Few bullet points — recruiters scan bullets faster than paragraphs.")
    return flags
