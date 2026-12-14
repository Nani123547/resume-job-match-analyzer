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
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIVACY = (
    "Privacy: resume and job text stay in memory for this session only. "
    "Not written to disk, not stored, not logged."
)

CSS = """
<style>
  .block-container { padding-top: 1.1rem; max-width: 1100px; }
  div[data-testid="stMetric"] {
    background: linear-gradient(180deg, #ffffff 0%, #f4f7fb 100%);
    border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px 14px;
    box-shadow: 0 1px 2px rgba(15, 41, 66, 0.04);
  }
  div[data-testid="stMetric"] label { color: #64748b !important; }
  .chip-wrap { display: flex; flex-wrap: wrap; gap: 6px; margin: 0.25rem 0 0.75rem; }
  .chip {
    display: inline-block; padding: 4px 10px; border-radius: 999px;
    font-size: 0.85rem; line-height: 1.3; border: 1px solid transparent;
  }
  .chip-ok { background: #e8f5ee; color: #166534; border-color: #bbf7d0; }
  .chip-miss { background: #fef2f2; color: #991b1b; border-color: #fecaca; }
  .chip-extra { background: #eff6ff; color: #1e40af; border-color: #bfdbfe; }
  .tip-card {
    background: #fffbeb; border-left: 4px solid #f59e0b;
    padding: 0.65rem 0.9rem; border-radius: 0 8px 8px 0; margin-bottom: 0.45rem;
  }
  .hero {
    background: linear-gradient(135deg, #0f2942 0%, #1f4b7a 55%, #3b82c4 100%);
    color: #fff; padding: 1.15rem 1.4rem; border-radius: 16px; margin-bottom: 0.35rem;
    box-shadow: 0 8px 24px rgba(15, 41, 66, 0.18);
  }
  .hero h1 { color: #fff !important; font-size: 1.6rem; margin: 0 0 0.35rem; }
  .hero p { color: #dbeafe; margin: 0; font-size: 0.95rem; }
  .byline { text-align: center; color: #64748b; font-size: 0.95rem; margin: 0.35rem 0 0.85rem; }
  .byline strong { color: #1f4b7a; }
  .privacy {
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 0.55rem 0.85rem; font-size: 0.88rem; color: #475569; margin-bottom: 0.85rem;
  }
</style>
"""


def _load_upload(upload) -> str:
    if upload is None:
        return ""
    return extract_text(upload.getvalue(), upload.name)


def _init_state() -> None:
    st.session_state.setdefault("resume_text", "")
    st.session_state.setdefault("job_text", "")
    st.session_state.setdefault("welcome_seen", False)


def _load_samples() -> None:
    st.session_state.resume_text = SAMPLE_RESUME.strip()
    st.session_state.job_text = SAMPLE_JOB.strip()


def _chips(items: list[str], kind: str) -> str:
    if not items:
        return "<span style='color:#94a3b8'>None</span>"
    cls = {"ok": "chip-ok", "miss": "chip-miss", "extra": "chip-extra"}[kind]
    inner = "".join(f'<span class="chip {cls}">{x}</span>' for x in items)
    return f'<div class="chip-wrap">{inner}</div>'


@st.dialog("Welcome")
def _welcome() -> None:
    st.markdown("### Resume-to-Job Match Analyzer")
    st.markdown(
        """
**What this app does**  
Compare a resume to a job posting. You get a clear 0–100 match score, matched and missing skills, keyword gaps, and short improvement tips.

**How it works**  
1. Read resume + job text (paste or PDF/DOCX) **in memory only**  
2. Detect skills from a fixed catalog (Python, FastAPI, AWS, Kafka, …)  
3. Check important job keywords against the resume  
4. Measure wording overlap with **TF-IDF** cosine similarity  
5. Combine: **skills 55% + keywords 25% + wording 20%**

**Technologies used**  
`Python` · `Streamlit` · `pypdf` · `python-docx` · `scikit-learn` · `pytest`

No API key. No data saved. Try **Load sample pair** for a quick demo.
        """
    )
    st.markdown("---")
    st.markdown("**Koteswararao Kanaparthi**  \nSoftware Engineer | Python Backend Engineer")
    if st.button("Got it — let's go", type="primary", use_container_width=True):
        st.session_state.welcome_seen = True
        st.rerun()


def main() -> None:
    _init_state()
    st.markdown(CSS, unsafe_allow_html=True)

    if not st.session_state.welcome_seen:
        _welcome()

    st.markdown(
        """
        <div class="hero">
          <h1>Resume-to-Job Match Analyzer</h1>
          <p>Score skill overlap, spot gaps, and get concrete edits — in about ten seconds.</p>
        </div>
        <p class="byline">Built by <strong>Koteswararao Kanaparthi</strong><br/>Software Engineer | Python Backend Engineer</p>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="privacy">{PRIVACY}</div>', unsafe_allow_html=True)

    top = st.columns([3, 1])
    with top[1]:
        if st.button("About / intro", use_container_width=True):
            st.session_state.welcome_seen = False
            st.rerun()

    with st.sidebar:
        st.markdown("### How the score works")
        st.markdown(
            """
            **0–100** from three parts:

            | Signal | Weight |
            | --- | --- |
            | Skills (catalog) | 55% |
            | Job keywords | 25% |
            | TF-IDF wording | 20% |

            **Labels:** 80+ strong · 60–79 good · 40–59 partial · &lt;40 weak

            Screening aid only — not a hiring decision.
            """
        )
        st.caption("Koteswararao Kanaparthi")

    st.markdown("##### Inputs")
    a1, a2 = st.columns(2)
    with a1:
        st.markdown("**Resume**")
        resume_file = st.file_uploader(
            "PDF, DOCX, or TXT · max 2 MB",
            type=["pdf", "docx", "txt", "text"],
            key="resume_file",
            label_visibility="collapsed",
        )
        resume_text = st.text_area(
            "Resume text",
            height=300,
            key="resume_text",
            placeholder="Paste resume text, or use Load sample pair…",
            label_visibility="collapsed",
        )
    with a2:
        st.markdown("**Job description**")
        job_file = st.file_uploader(
            "Job file",
            type=["pdf", "docx", "txt", "text"],
            key="job_file",
            label_visibility="collapsed",
        )
        job_text = st.text_area(
            "Job text",
            height=300,
            key="job_text",
            placeholder="Paste the job posting…",
            label_visibility="collapsed",
        )

    c1, c2, c3 = st.columns([1.1, 1.1, 2])
    c1.button(
        "Load sample pair",
        use_container_width=True,
        on_click=_load_samples,
        help="Synthetic resume + job (no real personal data)",
    )
    run = c2.button("Analyze match", type="primary", use_container_width=True)
    c3.caption("Load the sample, then analyze. File uploads override paste when present.")

    if not run:
        st.info("Load the sample pair or paste your own texts, then click **Analyze match**.")
        return

    try:
        resume, job = resume_text, job_text
        if resume_file is not None:
            resume = _load_upload(resume_file)
        if job_file is not None:
            job = _load_upload(job_file)
        resume = validate_text(resume, "Resume")
        job = validate_text(job, "Job description")
    except ValueError as exc:
        st.error(str(exc))
        return
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not read an upload: {exc}")
        return

    result = score_match(resume, job)

    st.markdown("---")
    st.markdown("##### Results")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall", f"{result.overall:.1f}", result.label)
    m2.metric("Skills", f"{result.skill_score:.1f}")
    m3.metric("Keywords", f"{result.keyword_score:.1f}")
    m4.metric("Wording", f"{result.text_score:.1f}")
    st.progress(min(1.0, result.overall / 100.0))

    left, right = st.columns(2)
    with left:
        st.markdown("**Matched skills**")
        st.markdown(_chips(result.matched_skills, "ok"), unsafe_allow_html=True)
        st.markdown("**Matched keywords**")
        st.markdown(_chips(result.matched_keywords, "ok"), unsafe_allow_html=True)
        if result.extra_skills:
            st.markdown("**On resume, not asked for**")
            st.markdown(_chips(result.extra_skills, "extra"), unsafe_allow_html=True)
    with right:
        st.markdown("**Missing skills**")
        st.markdown(_chips(result.missing_skills, "miss"), unsafe_allow_html=True)
        st.markdown("**Missing keywords**")
        st.markdown(_chips(result.missing_keywords, "miss"), unsafe_allow_html=True)

    st.markdown("**Suggestions**")
    for tip in result.suggestions:
        st.markdown(f'<div class="tip-card">{tip}</div>', unsafe_allow_html=True)

    if result.weak_flags:
        with st.expander("Weak section flags"):
            for flag in result.weak_flags:
                st.markdown(f"- {flag}")

    st.caption(PRIVACY)
    st.markdown(
        '<p class="byline">Built by <strong>Koteswararao Kanaparthi</strong></p>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
