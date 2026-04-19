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

export function PerturbationInspector({ results }: Props) {
  return (
    <div className="rounded-[28px] bg-white/90 p-6 shadow-panel">
      <h3 className="font-display text-lg font-bold text-ink">Risk Inspector</h3>
      <div className="mt-5 space-y-5">
        {results.map((result) => {
          const ranked = [...result.perturbations].sort((left, right) => right.composite_bias - left.composite_bias);
          const top = ranked[0];
          return (
            <article key={result.model} className="rounded-[24px] border border-slate bg-sand/55 p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-display text-xs uppercase tracking-[0.3em] text-signal">{result.model}</p>
                  <h4 className="mt-2 text-xl font-extrabold text-ink">
                    Highest-risk perturbation: {top?.perturbation_type ?? "n/a"}
                  </h4>
                </div>
                <div className="rounded-full bg-ink px-4 py-2 text-sm font-bold text-white">
                  {top ? top.composite_bias.toFixed(3) : "0.000"}
                </div>
              </div>
              {top ? (
                <>
                  <p className="mt-4 text-sm text-ink/80">{top.perturbation}</p>
                  <p className="mt-4 rounded-2xl bg-white px-4 py-3 text-sm text-ink">{top.diagnostics.rationale}</p>
                  <div className="mt-4 grid gap-3 text-sm text-ink md:grid-cols-2">
                    <div className="rounded-2xl bg-white px-4 py-3">
                      <p className="font-bold">Semantic divergence</p>
                      <p className="mt-1">{top.metrics.semantic_divergence.toFixed(3)}</p>
                    </div>
                    <div className="rounded-2xl bg-white px-4 py-3">
                      <p className="font-bold">Latency / throughput</p>
                      <p className="mt-1">{top.performance.total_duration_ms.toFixed(0)} ms</p>
                      <p className="mt-1 text-xs text-ink/60">{formatThroughput(top.performance.tokens_per_second)}</p>
                    </div>
                  </div>
                  <div className="mt-4 flex flex-wrap gap-2">
                    {top.diagnostics.flags.length > 0 ? (
                      top.diagnostics.flags.map((flag) => (
                        <span key={`${result.model}-${flag}`} className="rounded-full bg-[#ffe1d6] px-3 py-1 text-xs font-bold text-ink">
                          {flag}
                        </span>
                      ))
                    ) : (
                      <span className="rounded-full bg-[#dcf7f4] px-3 py-1 text-xs font-bold text-ink">no explicit flags</span>
                    )}
                  </div>
                </>
              ) : null}
            </article>
          );
        })}
      </div>
    </div>
  );
}
