from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.audit import AuditJobResponse, AuditRequest, AuditResultResponse
from app.services.audit import AuditOrchestrator

router = APIRouter()


@router.get("/health", tags=["system"])
def api_health() -> dict[str, str]:
    return {"status": "healthy"}


@router.post("/audit", response_model=AuditJobResponse, status_code=status.HTTP_202_ACCEPTED, tags=["audit"])
def create_audit(payload: AuditRequest, db: Session = Depends(get_db)) -> AuditJobResponse:
    orchestrator = AuditOrchestrator(db)
    try:
        job = orchestrator.submit(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Audit execution failed: {exc}",
        ) from exc
    return AuditJobResponse(
        audit_id=job.audit_id,
        status=job.status,
        mode=job.mode,
        results=job.results,
    )


@router.get("/audit/{audit_id}", response_model=AuditResultResponse, tags=["audit"])
def get_audit(audit_id: str, db: Session = Depends(get_db)) -> AuditResultResponse:
    orchestrator = AuditOrchestrator(db)
    result = orchestrator.fetch(audit_id)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")
    return result
