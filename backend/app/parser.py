import json
from io import BytesIO
from typing import Optional

import pdfplumber

from .llm_client import call_llm

EXTRACTION_PROMPT = """You are a resume parsing engine. Read the resume text
below and return ONLY a JSON object (no markdown fences, no commentary)
with exactly these keys:

{{
  "name": "<candidate full name or null>",
  "skills": ["<skill1>", "<skill2>", ...],
  "experience_years": <approximate total years of professional experience as a number, or null>,
  "education": ["<degree, institution>", ...],
  "summary": "<2-3 sentence neutral summary of the candidate's background>"
}}

Resume text:
---
{resume_text}
---

Return only the JSON object."""


def extract_text(filename: str, file_bytes: bytes) -> str:
    if filename.lower().endswith(".pdf"):
        text_parts = []
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        return "\n".join(text_parts).strip()
    return file_bytes.decode("utf-8", errors="ignore").strip()


def extract_profile(resume_text: str) -> dict:
    prompt = EXTRACTION_PROMPT.format(resume_text=resume_text[:12000])
    raw_response = call_llm(prompt, max_tokens=800)

    if raw_response is None:
        return {
            "name": None,
            "skills": [],
            "experience_years": None,
            "education": [],
            "summary": None,
        }

    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        data = {
            "name": None,
            "skills": [],
            "experience_years": None,
            "education": [],
            "summary": raw_response[:300],
        }

    data.setdefault("name", None)
    data.setdefault("skills", [])
    data.setdefault("experience_years", None)
    data.setdefault("education", [])
    data.setdefault("summary", None)
    return data
