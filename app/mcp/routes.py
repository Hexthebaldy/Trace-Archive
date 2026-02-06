from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import db_session, require_token
from app.models.dto import ExperienceUpsertRequest, SearchRequest
from app.repositories.experience_repo import ExperienceRepository
from app.services.ingest_service import IngestService
from app.services.search_service import SearchService

mcp_router = APIRouter(prefix="/mcp", dependencies=[Depends(require_token)])


@mcp_router.post("/experience.upsert")
def tool_experience_upsert(payload: ExperienceUpsertRequest, db: Session = Depends(db_session)):
    return IngestService(db).upsert_experience(payload)


@mcp_router.post("/experience.search")
def tool_experience_search(payload: SearchRequest, db: Session = Depends(db_session)):
    return SearchService(db).search(payload)


@mcp_router.get("/experience.get/{experience_id}")
def tool_experience_get(experience_id: int, db: Session = Depends(db_session)):
    repo = ExperienceRepository(db)
    row = repo.get(experience_id)
    if not row:
        return {"error": "experience not found"}
    return {
        "id": row.id,
        "title": row.title,
        "problem": row.problem,
        "analysis_process": row.analysis_process,
        "solution": row.solution,
        "takeaways": row.takeaways,
        "tags": row.tags_json,
        "author": row.author,
        "updated_at": row.updated_at.isoformat(),
    }


@mcp_router.get("/tag.list")
def tool_tag_list(db: Session = Depends(db_session)):
    tags = ExperienceRepository(db).list_all_tags()
    return {"tags": tags}
