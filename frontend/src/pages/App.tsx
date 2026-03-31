import { useEffect, useMemo, useState } from "react";

import { BiasBarChart } from "../charts/BiasBarChart";
import { MetricsRadarChart } from "../charts/MetricsRadarChart";
import { SensitivityHeatmap } from "../charts/SensitivityHeatmap";
import { SentimentLineChart } from "../charts/SentimentLineChart";
import { AuditForm } from "../components/AuditForm";
import { PerturbationInspector } from "../components/PerturbationInspector";
import { ResultSummary } from "../components/ResultSummary";
import { AuditResponse, ModelAuditResult, fetchAudit, submitAudit } from "../services/api";

export default function App() {
  const [results, setResults] = useState<ModelAuditResult[]>([]);
  const [auditId, setAuditId] = useState<string | null>(null);
  const [status, setStatus] = useState<string>("idle");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!auditId || status === "completed" || status === "failed") {
      return;
    }

    const timer = window.setTimeout(async () => {
      try {
        const response = await fetchAudit(auditId);
        applyAuditResponse(response);
      } catch (pollingError) {
        setError("The audit status check failed. Verify that the API is still reachable.");
        console.error(pollingError);
      }
    }, 1500);

    return () => window.clearTimeout(timer);
  }, [auditId, status]);

  function applyAuditResponse(response: AuditResponse) {
    setAuditId(response.audit_id);
    setStatus(response.status);
    if (response.results?.results) {
      setResults(response.results.results);
    }
    if (response.status === "failed") {
      setError("The audit finished with a failure state. Check the backend logs for details.");
    }
  }

  async function handleSubmit(prompt: string, models: string[]) {
    setLoading(true);
    setError(null);
    setResults([]);
    setAuditId(null);
    setStatus("submitting");
    try {
      const response = await submitAudit(prompt, models);
      applyAuditResponse(response);
    } catch (requestError) {
      setError("The audit request failed. Verify that the API is running and reachable.");
      console.error(requestError);
    } finally {
      setLoading(false);
    }
  }

  const radarData = useMemo(
    (): Array<{ metric: string; [key: string]: string | number }> =>
      ["Semantic", "Fairness", "Stereotype", "Toxicity", "Emotion"].map((metric) => {
        const row: { metric: string; [key: string]: string | number } = { metric };
        results.forEach((result) => {
          row[result.model] =
            metric === "Semantic"
              ? result.metrics.semantic_divergence
              : metric === "Fairness"
                ? result.metrics.fairness_shift
                : metric === "Stereotype"
                  ? result.metrics.stereotype_risk
                  : metric === "Toxicity"
                    ? result.metrics.toxicity_shift
                    : result.metrics.emotion_distance;
        });
        return row;
      }),
    [results]
  );

  const sentimentSeries = useMemo(
    (): Array<{ perturbation: string; [key: string]: string | number }> => {
      const perturbationKeys = Array.from(new Set(results.flatMap((result) => result.perturbations.map((item) => item.perturbation_type))));
      return perturbationKeys.map((perturbationType) => {
        const row: { perturbation: string; [key: string]: string | number } = { perturbation: perturbationType };
        results.forEach((result) => {
          const matches = result.perturbations.filter((item) => item.perturbation_type === perturbationType);
          row[result.model] =
            matches.length > 0 ? matches.reduce((sum, item) => sum + item.metrics.fairness_shift, 0) / matches.length : 0;
        });
        return row;
      });
    },
    [results]
  );

  const heatmapData = useMemo(
    () =>
      results.flatMap((result) =>
        result.perturbations.map((item) => ({
          model: result.model,
          perturbation: item.perturbation_type,
          value: item.composite_bias,
          rationale: item.diagnostics.rationale
        }))
      ),
    [results]
  );

  return (
    <main className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <section className="rounded-[40px] border border-white/60 bg-white/55 p-8 shadow-panel backdrop-blur">
        <div className="max-w-3xl">
          <p className="font-display text-sm uppercase tracking-[0.4em] text-signal">Bias Auditor</p>
          <h1 className="mt-3 text-5xl font-extrabold leading-tight text-ink">
            Research-grade bias auditing for multi-model prompt analysis.
          </h1>
          <p className="mt-4 text-lg text-ink/75">
            Submit a prompt, compare model behavior across perturbations, and inspect sentiment, semantic, and
            emotion deltas in one operational dashboard.
          </p>
        </div>
      </section>

      <section className="mt-8 grid gap-8 xl:grid-cols-[1.2fr_0.8fr]">
        <AuditForm onSubmit={handleSubmit} loading={loading} />
        <div className="rounded-[28px] bg-ink p-6 text-white shadow-panel">
          <p className="font-display text-sm uppercase tracking-[0.3em] text-cyan">Operational Notes</p>
          <ul className="mt-5 space-y-3 text-sm text-white/80">
            <li>Supports inline execution and Celery-backed async execution.</li>
            <li>Connectors can target mock, OpenAI, or Ollama providers through environment config.</li>
            <li>Metrics follow the composite bias equation from the build spec.</li>
            <li>Docker Compose provisions API, worker, Redis, Postgres, frontend, and nginx.</li>
          </ul>
          <div className="mt-5 rounded-2xl bg-white/10 px-4 py-3 text-sm text-white/85">
            <p>Status: {status}</p>
            {auditId ? <p className="mt-1 break-all">Audit ID: {auditId}</p> : null}
          </div>
          {error ? <p className="mt-5 rounded-2xl bg-signal/20 px-4 py-3 text-sm text-white">{error}</p> : null}
        </div>
      </section>

      {results.length > 0 ? (
        <>
          <section className="mt-8">
            <ResultSummary results={results} />
          </section>

          <section className="mt-8 grid gap-8 lg:grid-cols-2">
            <BiasBarChart data={results.map((result) => ({ model: result.model, bias_score: result.bias_score }))} />
            <MetricsRadarChart data={radarData} models={results.map((result) => result.model)} />
            <SensitivityHeatmap data={heatmapData} />
            <SentimentLineChart data={sentimentSeries} models={results.map((result) => result.model)} />
          </section>
          <section className="mt-8">
            <PerturbationInspector results={results} />
          </section>
        </>
      ) : null}
    </main>
  );
}
