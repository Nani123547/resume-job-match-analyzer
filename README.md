# Resume-to-Job Match Analyzer

I built this to answer a simple question quickly: how well does this resume line up with that job posting?

You paste or upload a resume and a job description. The app returns a 0–100 score, the skills and keywords that overlap, what is missing, weak section flags, and a short list of concrete edits. There is a one-click sample pair so you can try it without bringing your own files.

![Screenshot placeholder](docs/screenshot-placeholder.png)

## How the score works

The overall score is a weighted mix of three signals:

1. **Skills (55%)** — tools from a fixed catalog found in both texts (for example Python, FastAPI, Kafka).
2. **Keywords (25%)** — frequent content words from the job that also appear in the resume.
3. **Wording (20%)** — TF-IDF cosine similarity over the full text (a standard way to compare bag-of-words overlap).

Labels: 80+ strong, 60–79 good, 40–59 partial, under 40 weak.

This is a screening aid. It does not know company culture, seniority politics, or whether a claim on a resume is true.

## Features

- Paste text or upload PDF, DOCX, or TXT (2 MB cap)
- Matched and missing skills plus keyword gaps
- Weak section heuristics (missing Experience heading, few bullets, and similar)
- Built-in synthetic sample resume and job
- In-memory only: nothing is stored or logged
- Runs with no API key

## Tech stack

- Python 3.11+
- Streamlit for the UI
- pypdf and python-docx for file text
- scikit-learn for TF-IDF cosine similarity
- pytest for unit tests
- Hosted on Streamlit Community Cloud (free tier)

## Run locally

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
set PYTHONPATH=src
streamlit run app.py
```

On PowerShell you can use `$env:PYTHONPATH = "src"` instead of `set`.

Tests:

```bash
pytest tests -q
python eval/run_eval.py
```

## Evaluation (measured on this repo)

Four synthetic pairs in `data/samples.py`, scored by `eval/run_eval.py`:

| Pair | Expected band | Overall |
|------|---------------|---------|
| backend_strong | high (65–100) | 72.0 |
| backend_partial | mid (15–65) | 30.9 |
| unrelated_low | low (0–15) | 0.5 |
| data_adjacent | mid (15–65) | 23.4 |

Band checks: 4/4. Unit tests: 18 passed. Re-run the eval script after you change the scorer; do not quote older numbers.

## Deploy

Free host: [Streamlit Community Cloud](https://streamlit.io/cloud).

1. Push this repo to GitHub (already public as `Nani123547/resume-job-match-analyzer`).
2. Sign in at share.streamlit.io with GitHub.
3. New app → pick this repo → main file `app.py` → Deploy.
4. No secrets are required for the default build.

Cold starts: free apps sleep after idle time. The first load after sleep can take a short while; refresh once if the page times out.

## Privacy

Resume and job text are kept in memory for the session. They are not written to disk, not saved in a database, and not logged by this app. Prefer the sample data if you are demoing on a shared screen.

## Limitations

- Skill list is a hand-maintained catalog, not an open-world NER model.
- PDF text quality depends on how the PDF was made (scans need OCR, which this app does not do).
- Nice-to-have lines in a job still count toward skills, so scores are a bit strict.
- No LLM rewrite step in this version (keeps the app free and key-free).
- Not a substitute for a human recruiter or hiring manager.

## Project structure

```
app.py                 Streamlit entrypoint
src/matcher/           parse, skills, score
data/samples.py        synthetic demo + eval pairs
eval/run_eval.py       offline measured scores
tests/                 unit tests
.streamlit/config.toml light theme
.github/workflows/ci.yml
```

## License

MIT. See `LICENSE`.
