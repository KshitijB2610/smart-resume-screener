import json
import re
from typing import Tuple

from .llm_client import call_llm

MATCH_PROMPT = """Compare the following resume with this job description and
rate fit on a scale of 1-10 with justification.

Return ONLY a JSON object with exactly these keys, no markdown fences:
{{
  "score": <number from 1 to 10>,
  "justification": "<2-4 sentence explanation citing specific overlaps and gaps>"
}}

Job Description ({job_title}):
---
{job_description}
---

Resume:
---
{resume_text}
---

Return only the JSON object."""


def score_resume_against_job(
    resume_text: str, job_title: str, job_description: str
) -> Tuple[float, str]:
    prompt = MATCH_PROMPT.format(
        job_title=job_title,
        job_description=job_description[:6000],
        resume_text=resume_text[:8000],
    )
    raw_response = call_llm(prompt, max_tokens=400)

    if raw_response is None:
        return 0.0, (
            "LLM not reachable (is Ollama running locally?), so no score "
            "could be computed."
        )

    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1)

    try:
        data = json.loads(cleaned)
        score = float(data.get("score", 0))
        justification = str(data.get("justification", "")).strip()
        return score, justification
    except (json.JSONDecodeError, ValueError, TypeError):
        match = re.search(r"\b([0-9]|10)(\.\d+)?\b", raw_response)
        score = float(match.group()) if match else 0.0
        return score, raw_response[:400]
