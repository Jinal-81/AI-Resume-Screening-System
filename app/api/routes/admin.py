from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.models.domain import CandidateModel, CandidateResponse, JobModel

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])

@router.get("/candidates/{job_id}", response_model=List[CandidateResponse])
def get_candidates_for_job(job_id: int, db: Session = Depends(get_db)):
    """
    Get all candidates for a specific job, ranked by match score descending.
    """
    # Verify job
    job = db.query(JobModel).filter(JobModel.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    candidates = (
        db.query(CandidateModel)
        .filter(CandidateModel.job_id == job_id)
        .order_by(CandidateModel.match_score.desc())
        .all()
    )
    return candidates
