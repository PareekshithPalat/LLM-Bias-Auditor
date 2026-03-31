import json

from app.db.session import SessionLocal
from app.models.audit import AuditRun
from app.schemas.audit import AuditRequest
from app.services.audit import run_audit
from app.workers.celery_app import celery_app


@celery_app.task(name="audit.execute")
def execute_audit_task(audit_id: str, payload: dict) -> dict:
    db = SessionLocal()
    record = None
    try:
        record = db.get(AuditRun, audit_id)
        if record is None:
            return {"status": "missing"}
        record.status = "running"
        db.add(record)
        db.commit()

        result = run_audit(AuditRequest.model_validate(payload))
        record.status = "completed"
        record.result_json = result.model_dump_json()
        db.add(record)
        db.commit()
        return {"status": "completed", "result": json.loads(result.model_dump_json())}
    except Exception:
        if record is not None:
            record.status = "failed"
            db.add(record)
            db.commit()
        raise
    finally:
        db.close()
