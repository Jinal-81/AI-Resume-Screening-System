from fastapi import FastAPI
from app.core.config import settings
from app.db.session import engine, Base

# Import models to ensure they are registered with SQLAlchemy
from app.models.domain import JobModel, CandidateModel

# Ensure tables are created (in production, use Alembic migrations instead)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    description="AI-powered API for extracting skills from resumes and matching with job descriptions.",
    version=settings.VERSION,
)

from app.api.routes import jobs, candidates, admin

@app.get("/")
def root():
    return {"message": "Welcome to the AI Resume Screening API. Visit /docs for Swagger UI."}

app.include_router(jobs.router, prefix=settings.API_V1_STR)
app.include_router(candidates.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)
