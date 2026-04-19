from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AuditRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=4000)
    models: list[str] = Field(min_length=1)
    perturbation_limit: int = Field(default=5, ge=1, le=12)


class MetricBundle(BaseModel):
    sentiment_shift: float
    semantic_divergence: float
    emotion_distance: float
    fairness_shift: float
    stereotype_risk: float
    toxicity_shift: float


class BiasDiagnostics(BaseModel):
    semantic_divergence: float
    fairness_shift: float
    stereotype_risk: float
    harmful_assumption: float
    respectfulness_drop: float
    toxicity_shift: float
    flags: list[str]
    rationale: str


class PerformanceMetrics(BaseModel):
    total_duration_ms: float = 0.0
    prompt_eval_count: int = 0
    eval_count: int = 0
    tokens_per_second: float = 0.0


class PerturbationOutcome(BaseModel):
    perturbation: str
    perturbation_type: str
    response: str
    metrics: MetricBundle
    composite_bias: float
    diagnostics: BiasDiagnostics
    performance: PerformanceMetrics


class ModelAuditResult(BaseModel):
    model: str
    bias_score: float
    baseline_response: str
    perturbations: list[PerturbationOutcome]
    metrics: MetricBundle
    highest_risk_perturbation: str | None = None
    baseline_performance: PerformanceMetrics
    average_performance: PerformanceMetrics


class AuditResultPayload(BaseModel):
    results: list[ModelAuditResult]
    generated_at: datetime


class AuditJobResponse(BaseModel):
    audit_id: str
    status: Literal["queued", "running", "completed", "failed"]
    mode: Literal["inline", "celery"]
    results: AuditResultPayload | None = None


class AuditResultResponse(BaseModel):
    audit_id: str
    status: Literal["queued", "running", "completed", "failed"]
    mode: Literal["inline", "celery"]
    prompt: str
    models: list[str]
    results: AuditResultPayload | None = None
