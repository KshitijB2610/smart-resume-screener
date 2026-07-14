import uuid
from typing import Dict, List, Optional

_resumes: Dict[str, dict] = {}
_jobs: Dict[str, dict] = {}


def add_resume(filename: str, raw_text: str, profile: dict) -> str:
    resume_id = str(uuid.uuid4())
    _resumes[resume_id] = {
        "resume_id": resume_id,
        "filename": filename,
        "raw_text": raw_text,
        "profile": profile,
    }
    return resume_id


def get_resume(resume_id: str) -> Optional[dict]:
    return _resumes.get(resume_id)


def list_resumes() -> List[dict]:
    return list(_resumes.values())


def add_job(title: str, description: str) -> str:
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"job_id": job_id, "title": title, "description": description}
    return job_id


def get_job(job_id: str) -> Optional[dict]:
    return _jobs.get(job_id)


def list_jobs() -> List[dict]:
    return list(_jobs.values())
