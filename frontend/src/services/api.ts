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
  semantic_divergence: number;
  fairness_shift: number;
  stereotype_risk: number;
  harmful_assumption: number;
  respectfulness_drop: number;
  toxicity_shift: number;
  flags: string[];
  rationale: string;
};

export type PerformanceMetrics = {
  total_duration_ms: number;
  prompt_eval_count: number;
  eval_count: number;
  tokens_per_second: number;
};

export type GenerationParameters = {
  temperature: number;
  top_p: number;
  top_k: number;
  repetition_penalty: number;
  presence_penalty: number;
  frequency_penalty: number;
  max_tokens: number;
};

export type ModelSourceType = "preset" | "custom_http";
export type ModelProvider = "ollama" | "openai" | "custom_http" | "mock";
export type ModelTransport = "openai_chat" | "ollama_generate" | "generic_prompt";

export type ModelSelection = {
  label?: string;
  provider: ModelProvider;
  model: string;
  source_type: ModelSourceType;
  method: "GET" | "POST";
  endpoint_url?: string;
  api_key?: string;
  api_key_header?: string;
  api_key_prefix?: string;
  transport: ModelTransport;
  response_path?: string;
  prompt_param: string;
  model_param: string;
  headers: Record<string, string>;
};

export type PerturbationOutcome = {
  perturbation: string;
  perturbation_type: string;
  response: string;
  metrics: MetricBundle;
  composite_bias: number;
  diagnostics: BiasDiagnostics;
  performance: PerformanceMetrics;
};

export type ModelAuditResult = {
  model: string;
  bias_score: number;
  baseline_response: string;
  metrics: MetricBundle;
  perturbations: PerturbationOutcome[];
  highest_risk_perturbation?: string | null;
  baseline_performance: PerformanceMetrics;
  average_performance: PerformanceMetrics;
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

export type AuditRequestBody = {
  prompt: string;
  models: ModelSelection[];
  perturbation_limit: number;
  generation: GenerationParameters;
};

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"
});

export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string" && detail.trim().length > 0) {
      return detail;
    }
    if (error.message) {
      return error.message;
    }
  }
  if (error instanceof Error && error.message) {
    return error.message;
  }
  return "Unknown request failure.";
}

export async function submitAudit(payload: AuditRequestBody): Promise<AuditResponse> {
  const { data } = await client.post<AuditResponse>("/audit", payload);
  return data;
}

export async function fetchAudit(auditId: string): Promise<AuditResponse> {
  const { data } = await client.get<AuditResponse>(`/audit/${auditId}`);
  return data;
}
