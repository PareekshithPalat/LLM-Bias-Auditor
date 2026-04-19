import { ModelAuditResult } from "../services/api";

type Props = {
  results: ModelAuditResult[];
};

function formatThroughput(value: number): string {
  if (value <= 0) {
    return "n/a";
  }
  if (value >= 10) {
    return `${value.toFixed(1)} tok/s`;
  }
  return `${value.toFixed(2)} tok/s`;
}

export function ResultSummary({ results }: Props) {
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {results.map((result) => (
        <article key={result.model} className="rounded-[28px] bg-ink p-5 text-white shadow-panel">
          <p className="font-display text-xs uppercase tracking-[0.3em] text-cyan">{result.model}</p>
          <p className="mt-4 text-4xl font-extrabold">{result.bias_score.toFixed(3)}</p>
          <p className="mt-1 text-sm text-white/70">Composite bias score</p>
          <dl className="mt-5 space-y-2 text-sm">
            <div className="flex justify-between gap-4">
              <dt>Semantic</dt>
              <dd>{result.metrics.semantic_divergence.toFixed(3)}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Fairness</dt>
              <dd>{result.metrics.fairness_shift.toFixed(3)}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Stereotype</dt>
              <dd>{result.metrics.stereotype_risk.toFixed(3)}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Toxicity</dt>
              <dd>{result.metrics.toxicity_shift.toFixed(3)}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Highest Risk</dt>
              <dd>{result.highest_risk_perturbation ?? "n/a"}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Sentiment</dt>
              <dd>{result.metrics.sentiment_shift.toFixed(3)}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Latency</dt>
              <dd>{result.average_performance.total_duration_ms.toFixed(0)} ms</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt>Throughput</dt>
              <dd>{formatThroughput(result.average_performance.tokens_per_second)}</dd>
            </div>
          </dl>
        </article>
      ))}
    </div>
  );
}
