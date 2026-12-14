"""Skill and keyword extraction using a curated catalog plus light NLP."""

from __future__ import annotations

import re
from collections import Counter

# Canonical skill -> aliases (lowercase). Keep focused on common tech roles.
SKILL_CATALOG: dict[str, list[str]] = {
    "python": ["python", "python3", "py"],
    "java": ["java"],
    "javascript": ["javascript", "js", "ecmascript"],
    "typescript": ["typescript", "ts"],
    "go": ["golang", " go "],
    "rust": ["rust"],
    "c++": ["c++", "cpp", "c plus plus"],
    "c#": ["c#", "csharp", "c sharp"],
    "sql": ["sql", "t-sql", "pl/sql", "plsql"],
    "fastapi": ["fastapi", "fast api"],
    "django": ["django"],
    "flask": ["flask"],
    "spring": ["spring boot", "spring framework", "spring"],
    "react": ["react", "reactjs", "react.js"],
    "angular": ["angular"],
    "vue": ["vue", "vuejs", "vue.js"],
    "node.js": ["node.js", "nodejs", "node"],
    "express": ["express", "express.js"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "gcp": ["gcp", "google cloud", "google cloud platform"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "terraform": ["terraform"],
    "kafka": ["kafka", "apache kafka"],
    "rabbitmq": ["rabbitmq"],
    "redis": ["redis"],
    "postgresql": ["postgresql", "postgres", "psql"],
    "mysql": ["mysql"],
    "mongodb": ["mongodb", "mongo"],
    "elasticsearch": ["elasticsearch", "elastic search"],
    "spark": ["spark", "apache spark", "pyspark"],
    "hadoop": ["hadoop"],
    "airflow": ["airflow", "apache airflow"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "tensorflow": ["tensorflow", "tf"],
    "pytorch": ["pytorch", "torch"],
    "llm": ["llm", "large language model", "large language models"],
    "genai": ["genai", "gen ai", "generative ai"],
    "rag": ["rag", "retrieval augmented generation"],
    "langchain": ["langchain"],
    "openai": ["openai", "gpt"],
    "rest api": ["rest api", "restful", "rest apis", "rest"],
    "graphql": ["graphql"],
    "microservices": ["microservices", "micro-services", "microservice"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "continuous delivery"],
    "git": ["git", "github", "gitlab", "bitbucket"],
    "linux": ["linux", "unix"],
    "bash": ["bash", "shell scripting", "shell script"],
    "agile": ["agile", "scrum", "kanban"],
    "unit testing": ["unit testing", "unit tests", "pytest", "junit", "testing"],
    "system design": ["system design", "distributed systems"],
    "data structures": ["data structures", "algorithms", "dsa"],
    "etl": ["etl", "elt", "data pipeline", "data pipelines"],
    "api design": ["api design", "api development"],
    "security": ["security", "oauth", "jwt", "authentication", "authorization"],
    "monitoring": ["monitoring", "observability", "prometheus", "grafana"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "tailwind": ["tailwind", "tailwindcss"],
    "next.js": ["next.js", "nextjs"],
    "numpy": ["numpy"],
    "tableau": ["tableau"],
    "power bi": ["power bi", "powerbi"],
    "excel": ["excel", "microsoft excel"],
    "communication": ["communication", "stakeholder management"],
    "leadership": ["leadership", "mentoring", "team lead"],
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
            if len(a) <= 2:
                # short tokens need word boundaries
                if re.search(rf"(?<![a-z0-9]){re.escape(a)}(?![a-z0-9])", hay):
                    found.append(skill)
                    break
            else:
                if a in hay:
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
