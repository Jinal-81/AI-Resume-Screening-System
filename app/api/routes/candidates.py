from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
import os
import shutil

from app.db.session import get_db
from app.models.domain import CandidateModel, JobModel, CandidateResponse
from app.services.nlp import extract_text_from_pdf_bytes, extract_skills, calculate_match_score

router = APIRouter(prefix="/candidates", tags=["Candidates"])

# Ensure upload directory exists
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    name: str = Form(...),
    email: str = Form(...),
    job_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Verify Job exists
    job = db.query(JobModel).filter(JobModel.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Save file
    file_path = os.path.join(UPLOAD_DIR, f"{email}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Read bytes for passing to NLP
    with open(file_path, "rb") as f:
        pdf_bytes = f.read()

    # Process NLP
    extracted_text = extract_text_from_pdf_bytes(pdf_bytes)
    if not extracted_text:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    skills = extract_skills(extracted_text)
    match_score = calculate_match_score(extracted_text, job.description)

    # Save to DB
    new_candidate = CandidateModel(
        name=name,
        email=email,
        resume_file_path=file_path,
        extracted_text=extracted_text,
        skills=skills,
        match_score=match_score,
        job_id=job_id
    )
    db.add(new_candidate)
    db.commit()
    db.refresh(new_candidate)

    return new_candidate
