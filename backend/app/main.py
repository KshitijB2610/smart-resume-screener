from typing import List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware

from . import storage
from .matcher import score_resume_against_job
from .parser import extract_profile, extract_text
from .schemas import (
    ExtractedProfile,
    JobDescriptionIn,
    JobDescriptionOut,
    MatchRequest,
    MatchResult,
    ResumeOut,
    ShortlistResponse,
)

app = FastAPI(title="Smart Resume Screener API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/resumes", response_model=ResumeOut)
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(400, "Only .pdf or .txt resumes are supported.")

    file_bytes = await file.read()
    raw_text = extract_text(file.filename, file_bytes)
    if not raw_text:
        raise HTTPException(422, "Could not extract any text from this file.")

    profile = extract_profile(raw_text)
    resume_id = storage.add_resume(file.filename, raw_text, profile)

    return ResumeOut(
        resume_id=resume_id,
        filename=file.filename,
        profile=ExtractedProfile(**profile),
        raw_text_preview=raw_text[:300],
    )


@app.get("/api/resumes", response_model=List[ResumeOut])
def list_resumes():
    return [
        ResumeOut(
            resume_id=r["resume_id"],
            filename=r["filename"],
            profile=ExtractedProfile(**r["profile"]),
            raw_text_preview=r["raw_text"][:300],
        )
        for r in storage.list_resumes()
    ]


@app.post("/api/jobs", response_model=JobDescriptionOut)
def create_job(job: JobDescriptionIn):
    job_id = storage.add_job(job.title, job.description)
    return JobDescriptionOut(job_id=job_id, title=job.title, description=job.description)


@app.get("/api/jobs", response_model=List[JobDescriptionOut])
def list_jobs():
    return [JobDescriptionOut(**j) for j in storage.list_jobs()]


def _run_matches(job: dict, resume_ids: Optional[List[str]]) -> List[MatchResult]:
    resumes = (
        [storage.get_resume(rid) for rid in resume_ids]
        if resume_ids
        else storage.list_resumes()
    )
    resumes = [r for r in resumes if r is not None]
    if not resumes:
        raise HTTPException(404, "No matching resumes found.")

    results = []
    for r in resumes:
        score, justification = score_resume_against_job(
            r["raw_text"], job["title"], job["description"]
        )
        results.append(
            MatchResult(
                resume_id=r["resume_id"],
                filename=r["filename"],
                candidate_name=r["profile"].get("name"),
                score=score,
                justification=justification,
            )
        )
    results.sort(key=lambda x: x.score, reverse=True)
    return results


@app.post("/api/match", response_model=List[MatchResult])
def match(request: MatchRequest):
    job = storage.get_job(request.job_id)
    if job is None:
        raise HTTPException(404, "Job not found.")
    return _run_matches(job, request.resume_ids)


@app.get("/api/shortlist", response_model=ShortlistResponse)
def shortlist(job_id: str, threshold: float = 7.0):
    job = storage.get_job(job_id)
    if job is None:
        raise HTTPException(404, "Job not found.")
    all_results = _run_matches(job, None)
    shortlisted = [r for r in all_results if r.score >= threshold]
    return ShortlistResponse(job_id=job_id, threshold=threshold, results=shortlisted)
