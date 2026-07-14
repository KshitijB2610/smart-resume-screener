# Smart Resume Screener

Parses resumes, extracts structured candidate data, and uses an LLM to score
how well each candidate matches a job description — with a justification for
every score.

## Objective

Intelligently parse resumes, extract skills, and match them with job
descriptions, then surface a ranked, justified shortlist.

## Architecture

```
smart-resume-screener/
├── backend/                 FastAPI application
│   ├── app/
│   │   ├── main.py          API routes
│   │   ├── parser.py        PDF/text extraction + LLM-based structuring
│   │   ├── matcher.py       LLM-based resume <-> job scoring
│   │   ├── llm_client.py    Thin wrapper around the local Ollama server
│   │   ├── storage.py       In-memory data store (swap for a DB later)
│   │   ├── schemas.py       Pydantic request/response models
│   │   └── config.py        Env var loading
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 Static dashboard (no build step required)
│   ├── index.html
│   ├── style.css
│   └── script.js
├── sample_data/              Example resume + job description for demos
└── README.md
```

**Flow:**
1. User uploads a resume (PDF or `.txt`) → `parser.extract_text` pulls raw
   text → `parser.extract_profile` asks the LLM to return structured JSON
   (name, skills, experience, education, summary).
2. User pastes a job description → stored as-is.
3. User clicks "Run Matching" → for each stored resume, `matcher.score_resume_against_job`
   asks the LLM to rate fit 1–10 with a justification.
4. Results are sorted by score and filtered by a configurable threshold to
   produce the shortlist.

Data is kept in memory for simplicity (per the chosen scope); swapping
`storage.py` for a real database does not require touching the routes.

## LLM Usage

Two LLM calls per resume, both sent to a locally-running LLM via
[Ollama](https://ollama.com), model configurable via `OLLAMA_MODEL`
(defaults to `llama3.2`). No API key, no account, and no external
network call — the model runs entirely on your own machine. If you'd
rather use a cloud LLM instead, the entire integration lives in
`backend/app/llm_client.py`; nothing else in the codebase needs to
change.

**1. Structured extraction** (`parser.py`) — turns raw resume text into
JSON fields (name, skills, experience_years, education, summary).

**2. Match scoring** (`matcher.py`) — the assignment's example prompt:

> "Compare the following resume with this job description and rate fit on
> 1–10 with justification."

Both prompts instruct the model to return JSON only, which the backend
parses directly. If the model ever returns malformed JSON, the code falls
back gracefully (regex-extracts a score, or returns an empty profile)
rather than crashing the request.

## Setup

### Backend

First, install and start Ollama (one-time, no account needed):

```bash
# 1. Install from https://ollama.com/download (Mac/Windows/Linux)
# 2. Pull a model
ollama pull llama3.2
# 3. Ollama usually starts automatically after install.
#    If needed, start it manually:
ollama serve
```

Then set up the backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # defaults work out of the box with Ollama running
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000` (interactive docs at
`http://localhost:8000/docs`).

### Frontend

No build step needed — it's plain HTML/CSS/JS.

```bash
cd frontend
python -m http.server 5500
```

Open `http://localhost:5500` in a browser. (If you serve the backend on a
different host/port, update `API_BASE` at the top of `script.js`.)

## Try it with the sample data

1. Start the backend and frontend as above.
2. Paste the contents of `sample_data/sample_job_description.txt` into the
   Job Description box and save it.
3. Upload `sample_data/sample_resume.txt` as a resume.
4. Click "Run Matching" to see the score and justification.

## API Reference

| Method | Path              | Description                                  |
|--------|-------------------|-----------------------------------------------|
| POST   | `/api/resumes`    | Upload + parse a resume (PDF or .txt)         |
| GET    | `/api/resumes`    | List all parsed resumes                       |
| POST   | `/api/jobs`       | Save a job description                        |
| GET    | `/api/jobs`       | List saved job descriptions                   |
| POST   | `/api/match`      | Score specific (or all) resumes vs. a job     |
| GET    | `/api/shortlist`  | Score all resumes vs. a job, filter by score  |

## Notes on scope

- Storage is in-memory by design for this assignment (resets on restart).
- No `node_modules`, `.env`, build artifacts, or editor files are
  committed — see `.gitignore`.
- Only the packages strictly needed to run the app are listed in
  `requirements.txt`.
