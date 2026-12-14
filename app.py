"""Resume-to-Job Match Analyzer — Streamlit UI.

Resumes and job text are processed in memory only. Nothing is saved or logged.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from matcher import extract_text, score_match, validate_text  # noqa: E402
from data.samples import SAMPLE_JOB, SAMPLE_RESUME  # noqa: E402

st.set_page_config(
    page_title="Resume-to-Job Match Analyzer",
    page_icon=None,
    layout="wide",
)

PRIVACY = (
    "Privacy: your resume and job text stay in memory for this session only. "
    "They are not written to disk, not stored in a database, and not logged."
)


def _load_upload(upload) -> str:
    if upload is None:
        return ""
    return extract_text(upload.getvalue(), upload.name)


def main() -> None:
    st.title("Resume-to-Job Match Analyzer")
    st.caption(
        "See how a resume lines up with a job posting: matched skills, gaps, "
        "and concrete edits. Built as a portfolio project by Koteswararao Kanaparthi."
    )
    st.info(PRIVACY)

    with st.sidebar:
        st.header("How the score works")
        st.markdown(
            """
            Overall score is 0–100 from three parts:

            1. **Skills (55%)** — shared tools from a fixed catalog
            2. **Keywords (25%)** — important job words also in the resume
            3. **Wording (20%)** — TF-IDF cosine similarity of the full text

            Labels: 80+ strong, 60–79 good, 40–59 partial, below 40 weak.

            This is a screening aid, not a hiring decision.
            """
        )
        st.markdown(
            "Optional LLM tips are **not** enabled in this build so the app "
            "runs fully with no API key."
        )

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Resume")
        resume_file = st.file_uploader(
            "Upload PDF, DOCX, or TXT (max 2 MB)",
            type=["pdf", "docx", "txt", "text"],
            key="resume_file",
        )
        resume_text = st.text_area(
            "Or paste resume text",
            height=280,
            key="resume_text",
            placeholder="Paste resume text here…",
        )
    with col_b:
        st.subheader("Job description")
        job_file = st.file_uploader(
            "Upload job PDF, DOCX, or TXT (max 2 MB)",
            type=["pdf", "docx", "txt", "text"],
            key="job_file",
        )
        job_text = st.text_area(
            "Or paste job description",
            height=280,
            key="job_text",
            placeholder="Paste the job posting here…",
        )

    b1, b2, _b3 = st.columns([1, 1, 2])
    use_sample = b1.button("Load sample pair", use_container_width=True)
    run = b2.button("Analyze match", type="primary", use_container_width=True)

    if use_sample:
        st.session_state["resume_text"] = SAMPLE_RESUME.strip()
        st.session_state["job_text"] = SAMPLE_JOB.strip()
        st.rerun()

    if not run:
        st.markdown(
            "Tip: click **Load sample pair** for a one-click demo with synthetic data."
        )
        return

    try:
        resume = resume_text
        job = job_text
        if resume_file is not None:
            resume = _load_upload(resume_file)
        if job_file is not None:
            job = _load_upload(job_file)
        resume = validate_text(resume, "Resume")
        job = validate_text(job, "Job description")
    except ValueError as exc:
        st.error(str(exc))
        return
    except Exception as exc:  # noqa: BLE001 — show parse errors cleanly in UI
        st.error(f"Could not read an upload: {exc}")
        return

    result = score_match(resume, job)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall", f"{result.overall:.1f}", result.label)
    m2.metric("Skills", f"{result.skill_score:.1f}")
    m3.metric("Keywords", f"{result.keyword_score:.1f}")
    m4.metric("Wording", f"{result.text_score:.1f}")

    st.progress(min(1.0, result.overall / 100.0))

    left, right = st.columns(2)
    with left:
        st.subheader("Matched skills")
        st.write(", ".join(result.matched_skills) or "None detected")
        st.subheader("Matched keywords")
        st.write(", ".join(result.matched_keywords) or "None detected")
        if result.extra_skills:
            st.subheader("Skills on the resume not asked for")
            st.write(", ".join(result.extra_skills))
    with right:
        st.subheader("Missing skills")
        st.write(", ".join(result.missing_skills) or "None — nice coverage")
        st.subheader("Missing keywords")
        st.write(", ".join(result.missing_keywords) or "None — nice coverage")

    st.subheader("Suggestions")
    for tip in result.suggestions:
        st.markdown(f"- {tip}")

    if result.weak_flags:
        with st.expander("Weak section flags"):
            for flag in result.weak_flags:
                st.markdown(f"- {flag}")

    st.caption(PRIVACY)


if __name__ == "__main__":
    main()
