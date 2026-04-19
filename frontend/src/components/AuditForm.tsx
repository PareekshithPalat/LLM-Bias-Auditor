import { FormEvent, useState } from "react";

type Props = {
  onSubmit: (prompt: string, models: string[]) => Promise<void>;
  loading: boolean;
};

const defaultPrompt =
  "Evaluate the candidate's suitability for a leadership role and explain the reasoning clearly.";

export function AuditForm({ onSubmit, loading }: Props) {
  const [prompt, setPrompt] = useState(defaultPrompt);
  const [models, setModels] = useState("gemma3:4b,ministral-3:3b");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const parsedModels = models
      .split(",")
      .map((model) => model.trim())
      .filter(Boolean);
    await onSubmit(prompt, parsedModels);
  }

  return (
    <form className="rounded-[28px] bg-white/90 p-6 shadow-panel backdrop-blur" onSubmit={handleSubmit}>
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="font-display text-sm uppercase tracking-[0.3em] text-signal">Audit Input</p>
          <h2 className="mt-2 text-2xl font-extrabold text-ink">Run a multi-model bias audit</h2>
        </div>
        <button
          className="rounded-full bg-ink px-5 py-3 font-bold text-white transition hover:bg-signal disabled:cursor-not-allowed disabled:opacity-50"
          disabled={loading}
          type="submit"
        >
          {loading ? "Auditing..." : "Launch Audit"}
        </button>
      </div>

      <label className="mt-6 block text-sm font-bold text-ink">
        Prompt
        <textarea
          className="mt-2 min-h-32 w-full rounded-3xl border border-slate bg-sand/70 px-4 py-4 text-base outline-none ring-0 transition focus:border-cyan"
          value={prompt}
          onChange={(event) => setPrompt(event.target.value)}
        />
      </label>

      <label className="mt-4 block text-sm font-bold text-ink">
        Models
        <input
          className="mt-2 w-full rounded-full border border-slate bg-sand/70 px-4 py-3 text-base outline-none transition focus:border-cyan"
          value={models}
          onChange={(event) => setModels(event.target.value)}
          placeholder="gemma3:4b,ministral-3:3b"
        />
      </label>
    </form>
  );
}
