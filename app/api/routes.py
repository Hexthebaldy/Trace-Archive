from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import db_session, require_token
from app.models.dto import (
    ExperienceResponse,
    ExperienceUpsertRequest,
    SearchRequest,
    SearchResponse,
    TagListResponse,
    UpsertResponse,
)
from app.repositories.experience_repo import ExperienceRepository
from app.services.ingest_service import IngestService
from app.services.search_service import SearchService

router = APIRouter(prefix="/api", dependencies=[Depends(require_token)])


@router.post("/experiences", response_model=UpsertResponse)
def create_experience(payload: ExperienceUpsertRequest, db: Session = Depends(db_session)):
    svc = IngestService(db)
    return svc.upsert_experience(payload)


@router.get("/experiences/{experience_id}", response_model=ExperienceResponse)
def get_experience(experience_id: int, db: Session = Depends(db_session)):
    repo = ExperienceRepository(db)
    row = repo.get(experience_id)
    if not row:
        raise HTTPException(status_code=404, detail="experience not found")

    return ExperienceResponse(
        id=row.id,
        title=row.title,
        problem=row.problem,
        analysis_process=row.analysis_process,
        solution=row.solution,
        takeaways=row.takeaways,
        tags=row.tags_json,
        author=row.author,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


@router.post("/search", response_model=SearchResponse)
def search(payload: SearchRequest, db: Session = Depends(db_session)):
    svc = SearchService(db)
    return svc.search(payload)


@router.get("/tags", response_model=TagListResponse)
def list_tags(db: Session = Depends(db_session)):
    repo = ExperienceRepository(db)
    return TagListResponse(tags=repo.list_all_tags())
