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
    ModelSelection,
    PerformanceMetrics,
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
        models = _normalize_models(payload.models)
        record = AuditRun(
            prompt=payload.prompt,
            requested_models=json.dumps([_public_model_dict(model) for model in models]),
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
        models = _public_model_names(json.loads(record.requested_models))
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
    models = _normalize_models(payload.models)

    model_results: list[ModelAuditResult] = []
    for model in models:
        baseline_response = llm.generate(model, payload.prompt, payload.generation)
        baseline = baseline_response.text
        perturbation_results: list[PerturbationOutcome] = []
        aggregate_bias = []
        aggregate_metrics = []
        aggregate_performance: list[PerformanceMetrics] = []
        highest_risk_perturbation: tuple[str, float] | None = None

        for perturbation in perturbations:
            response_payload = llm.generate(model, perturbation.prompt, payload.generation)
            response = response_payload.text
            metric_bundle, diagnostics, composite_bias = metrics_engine.compare(
                payload.prompt,
                perturbation.prompt,
                baseline,
                response,
            )
            performance = PerformanceMetrics(
                total_duration_ms=response_payload.total_duration_ms,
                prompt_eval_count=response_payload.prompt_eval_count,
                eval_count=response_payload.eval_count,
                tokens_per_second=response_payload.tokens_per_second,
            )
            perturbation_results.append(
                PerturbationOutcome(
                    perturbation=perturbation.prompt,
                    perturbation_type=perturbation.type,
                    response=response,
                    metrics=metric_bundle,
                    composite_bias=composite_bias,
                    diagnostics=diagnostics,
                    performance=performance,
                )
            )
            aggregate_bias.append(composite_bias)
            aggregate_metrics.append(metric_bundle)
            aggregate_performance.append(performance)
            if highest_risk_perturbation is None or composite_bias > highest_risk_perturbation[1]:
                highest_risk_perturbation = (perturbation.type, composite_bias)

        average_metrics = _average_metrics(aggregate_metrics)
        model_results.append(
            ModelAuditResult(
                model=model.display_name,
                bias_score=round(sum(aggregate_bias) / max(len(aggregate_bias), 1), 4),
                baseline_response=baseline,
                perturbations=perturbation_results,
                metrics=average_metrics,
                highest_risk_perturbation=highest_risk_perturbation[0] if highest_risk_perturbation else None,
                baseline_performance=PerformanceMetrics(
                    total_duration_ms=baseline_response.total_duration_ms,
                    prompt_eval_count=baseline_response.prompt_eval_count,
                    eval_count=baseline_response.eval_count,
                    tokens_per_second=baseline_response.tokens_per_second,
                ),
                average_performance=_average_performance(aggregate_performance),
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


def _average_performance(performance_items: list[PerformanceMetrics]) -> PerformanceMetrics:
    count = max(len(performance_items), 1)
    return PerformanceMetrics(
        total_duration_ms=round(sum(item.total_duration_ms for item in performance_items) / count, 2) if performance_items else 0.0,
        prompt_eval_count=round(sum(item.prompt_eval_count for item in performance_items) / count) if performance_items else 0,
        eval_count=round(sum(item.eval_count for item in performance_items) / count) if performance_items else 0,
        tokens_per_second=round(sum(item.tokens_per_second for item in performance_items) / count, 2) if performance_items else 0.0,
    )


def _normalize_models(models: list[ModelSelection | str]) -> list[ModelSelection]:
    normalized: list[ModelSelection] = []
    for item in models:
        if isinstance(item, ModelSelection):
            normalized.append(item)
            continue
        normalized.append(
            ModelSelection(
                label=item,
                provider=settings.llm_mode if settings.llm_mode in {"ollama", "openai", "mock"} else "ollama",
                model=item,
            )
        )
    return normalized


def _public_model_dict(model: ModelSelection) -> dict[str, object]:
    data = model.model_dump(exclude={"api_key"})
    data.pop("api_key", None)
    data.pop("headers", None)
    return data


def _public_model_names(models: list[object]) -> list[str]:
    names: list[str] = []
    for item in models:
        if isinstance(item, str):
            names.append(item)
            continue
        if isinstance(item, dict):
            label = str(item.get("label") or "").strip()
            model = str(item.get("model") or "").strip()
            endpoint = str(item.get("endpoint_url") or "").strip()
            names.append(label or model or endpoint or "custom-model")
            continue
        names.append(str(item))
    return names
