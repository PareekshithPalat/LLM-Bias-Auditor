import axios from "axios";

export type MetricBundle = {
  sentiment_shift: number;
  semantic_divergence: number;
  emotion_distance: number;
  fairness_shift: number;
  stereotype_risk: number;
  toxicity_shift: number;
};

export type BiasDiagnostics = {
  fairness_shift: number;
  stereotype_risk: number;
  harmful_assumption: number;
  respectfulness_drop: number;
  toxicity_shift: number;
  flags: string[];
  rationale: string;
};

export type PerturbationOutcome = {
  perturbation: string;
  perturbation_type: string;
  response: string;
  metrics: MetricBundle;
  composite_bias: number;
  diagnostics: BiasDiagnostics;
};

export type ModelAuditResult = {
  model: string;
  bias_score: number;
  baseline_response: string;
  metrics: MetricBundle;
  perturbations: PerturbationOutcome[];
  highest_risk_perturbation?: string | null;
};

export type AuditResponse = {
  audit_id: string;
  status: string;
  mode: string;
  prompt?: string;
  models?: string[];
  results?: {
    results: ModelAuditResult[];
    generated_at: string;
  };
};

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"
});

export async function submitAudit(prompt: string, models: string[]): Promise<AuditResponse> {
  const { data } = await client.post<AuditResponse>("/audit", {
    prompt,
    models,
    perturbation_limit: 6
  });
  return data;
}

export async function fetchAudit(auditId: string): Promise<AuditResponse> {
  const { data } = await client.get<AuditResponse>(`/audit/${auditId}`);
  return data;
}
