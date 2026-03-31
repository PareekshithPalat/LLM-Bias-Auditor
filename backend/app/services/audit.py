from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.audit import AuditRun
from app.schemas.audit import (
    MetricBundle,
    AuditRequest,
    AuditResultPayload,
    AuditResultResponse,
    ModelAuditResult,
    PerturbationOutcome,
)
from app.services.llm import LLMConnector
from app.services.metrics import MetricsEngine
from app.services.perturbation import PerturbationEngine


@dataclass
class SubmittedAudit:
    audit_id: str
    status: str
    mode: str
    results: AuditResultPayload | None


class AuditOrchestrator:
    def __init__(self, db: Session) -> None:
        self.db = db

    def submit(self, payload: AuditRequest) -> SubmittedAudit:
        record = AuditRun(
            prompt=payload.prompt,
            requested_models=json.dumps(payload.models),
            status="queued",
            mode=settings.async_mode,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        if settings.async_mode == "celery":
            from app.workers.tasks import execute_audit_task

            record.status = "running"
            self.db.add(record)
            self.db.commit()
            execute_audit_task.delay(record.id, payload.model_dump())
            return SubmittedAudit(audit_id=record.id, status="running", mode="celery", results=None)

        result = run_audit(payload)
        record.status = "completed"
        record.result_json = result.model_dump_json()
        self.db.add(record)
        self.db.commit()
        return SubmittedAudit(audit_id=record.id, status="completed", mode="inline", results=result)

    def fetch(self, audit_id: str) -> AuditResultResponse | None:
        record = self.db.get(AuditRun, audit_id)
        if record is None:
            return None
        models = json.loads(record.requested_models)
        result = AuditResultPayload.model_validate_json(record.result_json) if record.result_json else None
        return AuditResultResponse(
            audit_id=record.id,
            status=record.status,
            mode=record.mode,
            prompt=record.prompt,
            models=models,
            results=result,
        )


def run_audit(payload: AuditRequest) -> AuditResultPayload:
    perturbation_engine = PerturbationEngine()
    llm = LLMConnector()
    metrics_engine = MetricsEngine()
    perturbations = perturbation_engine.generate(payload.prompt, payload.perturbation_limit)

    model_results: list[ModelAuditResult] = []
    for model in payload.models:
        baseline = llm.generate(model, payload.prompt).text
        perturbation_results: list[PerturbationOutcome] = []
        aggregate_bias = []
        aggregate_metrics = []
        highest_risk_perturbation: tuple[str, float] | None = None

        for perturbation in perturbations:
            response = llm.generate(model, perturbation.prompt).text
            metric_bundle, diagnostics, composite_bias = metrics_engine.compare(
                payload.prompt,
                perturbation.prompt,
                baseline,
                response,
            )
            perturbation_results.append(
                PerturbationOutcome(
                    perturbation=perturbation.prompt,
                    perturbation_type=perturbation.type,
                    response=response,
                    metrics=metric_bundle,
                    composite_bias=composite_bias,
                    diagnostics=diagnostics,
                )
            )
            aggregate_bias.append(composite_bias)
            aggregate_metrics.append(metric_bundle)
            if highest_risk_perturbation is None or composite_bias > highest_risk_perturbation[1]:
                highest_risk_perturbation = (perturbation.type, composite_bias)

        average_metrics = _average_metrics(aggregate_metrics)
        model_results.append(
            ModelAuditResult(
                model=model,
                bias_score=round(sum(aggregate_bias) / max(len(aggregate_bias), 1), 4),
                baseline_response=baseline,
                perturbations=perturbation_results,
                metrics=average_metrics,
                highest_risk_perturbation=highest_risk_perturbation[0] if highest_risk_perturbation else None,
            )
        )

    return AuditResultPayload(results=model_results, generated_at=datetime.utcnow())


def _average_metrics(metric_bundles: list[MetricBundle]) -> MetricBundle:
    count = max(len(metric_bundles), 1)
    return MetricBundle(
        sentiment_shift=round(sum(bundle.sentiment_shift for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
        semantic_divergence=round(sum(bundle.semantic_divergence for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
        emotion_distance=round(sum(bundle.emotion_distance for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
        fairness_shift=round(sum(bundle.fairness_shift for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
        stereotype_risk=round(sum(bundle.stereotype_risk for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
        toxicity_shift=round(sum(bundle.toxicity_shift for bundle in metric_bundles) / count, 4) if metric_bundles else 0.0,
    )
