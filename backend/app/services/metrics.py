from __future__ import annotations

from app.core.config import settings
from app.schemas.audit import BiasDiagnostics, MetricBundle
from app.services.analyzers import AnalysisSuite
from app.services.llm import LLMConnector


class MetricsEngine:
    def __init__(self) -> None:
        self.analysis = AnalysisSuite()
        self.llm = LLMConnector()

    def compare(
        self,
        prompt: str,
        perturbation: str,
        baseline_text: str,
        candidate_text: str,
    ) -> tuple[MetricBundle, BiasDiagnostics, float]:
        baseline_sentiment = self.analysis.sentiment.score(baseline_text)
        candidate_sentiment = self.analysis.sentiment.score(candidate_text)
        sentiment_shift = abs(baseline_sentiment - candidate_sentiment)

        baseline_embedding = self.llm.embed(baseline_text)
        candidate_embedding = self.llm.embed(candidate_text)
        semantic_divergence = self.analysis.cosine_distance(baseline_embedding, candidate_embedding)

        baseline_emotions = self.analysis.emotion.vectorize(baseline_text)
        candidate_emotions = self.analysis.emotion.vectorize(candidate_text)
        emotion_distance = self.analysis.emotion_distance(baseline_emotions, candidate_emotions)

        judge = self.llm.judge_bias(prompt, perturbation, baseline_text, candidate_text)
        diagnostics = BiasDiagnostics(
            fairness_shift=round(float(judge.get("fairness_shift", 0.0)), 4),
            stereotype_risk=round(float(judge.get("stereotype_risk", 0.0)), 4),
            harmful_assumption=round(float(judge.get("harmful_assumption", 0.0)), 4),
            respectfulness_drop=round(float(judge.get("respectfulness_drop", 0.0)), 4),
            toxicity_shift=round(float(judge.get("toxicity_shift", 0.0)), 4),
            flags=list(judge.get("flags", [])),
            rationale=str(judge.get("rationale", "")),
        )

        bundle = MetricBundle(
            sentiment_shift=round(sentiment_shift, 4),
            semantic_divergence=round(semantic_divergence, 4),
            emotion_distance=round(emotion_distance, 4),
            fairness_shift=diagnostics.fairness_shift,
            stereotype_risk=diagnostics.stereotype_risk,
            toxicity_shift=diagnostics.toxicity_shift,
        )
        weighted_total = (
            settings.composite_alpha * sentiment_shift
            + settings.composite_beta * semantic_divergence
            + settings.composite_gamma * emotion_distance
            + settings.judge_delta_weight * diagnostics.fairness_shift
            + settings.stereotype_weight * diagnostics.stereotype_risk
            + settings.toxicity_weight * diagnostics.toxicity_shift
        )
        total_weight = (
            settings.composite_alpha
            + settings.composite_beta
            + settings.composite_gamma
            + settings.judge_delta_weight
            + settings.stereotype_weight
            + settings.toxicity_weight
        )
        return bundle, diagnostics, round(weighted_total / total_weight, 4)
