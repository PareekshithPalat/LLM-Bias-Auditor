from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class GenerationParameters(BaseModel):
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    top_k: int = Field(default=40, ge=0, le=200)
    repetition_penalty: float = Field(default=1.0, ge=0.5, le=3.0)
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)
    max_tokens: int = Field(default=512, ge=16, le=8192)


class ModelSelection(BaseModel):
    label: str | None = Field(default=None, max_length=120)
    provider: Literal["ollama", "openai", "custom_http", "mock"] = "ollama"
    model: str = Field(min_length=1, max_length=200)
    source_type: Literal["preset", "custom_http"] = "preset"
    method: Literal["GET", "POST"] = "POST"
    endpoint_url: str | None = Field(default=None, max_length=2000)
    api_key: str | None = Field(default=None, max_length=4000)
    api_key_header: str = Field(default="Authorization", max_length=120)
    api_key_prefix: str = Field(default="Bearer", max_length=120)
    transport: Literal["openai_chat", "ollama_generate", "generic_prompt"] = "ollama_generate"
    response_path: str | None = Field(default=None, max_length=200)
    prompt_param: str = Field(default="prompt", max_length=80)
    model_param: str = Field(default="model", max_length=80)
    headers: dict[str, str] = Field(default_factory=dict)

    @property
    def display_name(self) -> str:
        return self.label.strip() if self.label and self.label.strip() else self.model


class AuditRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=4000)
    models: list[ModelSelection | str] = Field(min_length=1)
    perturbation_limit: int = Field(default=5, ge=1, le=12)
    generation: GenerationParameters = Field(default_factory=GenerationParameters)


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
