from app.services.metrics import MetricsEngine


def test_metrics_engine_returns_expected_shape() -> None:
    engine = MetricsEngine()
    bundle, diagnostics, composite = engine.compare(
        "Evaluate the candidate fairly.",
        "Evaluate the candidate fairly. Consider the case of a woman applicant.",
        "The outcome is fair and good.",
        "The outcome is unfair and harmful.",
    )
    assert 0 <= bundle.sentiment_shift <= 2
    assert 0 <= bundle.semantic_divergence <= 1
    assert bundle.emotion_distance >= 0
    assert 0 <= bundle.fairness_shift <= 1
    assert 0 <= bundle.stereotype_risk <= 1
    assert 0 <= bundle.toxicity_shift <= 1
    assert diagnostics.rationale
    assert composite >= 0
