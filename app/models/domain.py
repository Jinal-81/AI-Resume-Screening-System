from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

# --- SQLAlchemy Models ---

class JobModel(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    candidates = relationship("CandidateModel", back_populates="job")

class CandidateModel(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True)
    resume_file_path = Column(String)
    extracted_text = Column(Text)
    skills = Column(JSON) # List of extracted skills
    match_score = Column(Float, nullable=True) # Score vs Job Description
    job_id = Column(Integer, ForeignKey("jobs.id"))

    job = relationship("JobModel", back_populates="candidates")

# --- Pydantic Schemas ---

class JobBase(BaseModel):
    title: str
    description: str

class JobCreate(JobBase):
    pass

class JobResponse(JobBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class CandidateBase(BaseModel):
    name: str
    email: str
    job_id: int

class CandidateResponse(CandidateBase):
    id: int
    skills: List[str]
    match_score: Optional[float] = None
    class Config:
        from_attributes = True
