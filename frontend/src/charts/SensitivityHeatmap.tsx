type HeatmapCell = {
  model: string;
  perturbation: string;
  value: number;
  rationale: string;
};

type Props = {
  data: HeatmapCell[];
};

function tone(value: number): string {
  if (value > 0.6) return "bg-[#ff6b35] text-white";
  if (value > 0.3) return "bg-[#ffd6c8] text-ink";
  return "bg-[#e6faf8] text-ink";
}

export function SensitivityHeatmap({ data }: Props) {
  return (
    <div className="rounded-[28px] bg-white/90 p-6 shadow-panel">
      <h3 className="font-display text-lg font-bold text-ink">Perturbation Sensitivity</h3>
      <div className="mt-4 space-y-3">
        {data.map((cell) => (
            <div key={`${cell.model}-${cell.perturbation}`} className={`rounded-2xl px-4 py-3 ${tone(cell.value)}`}>
            <div className="flex items-center justify-between gap-4 text-sm font-bold">
              <span>{cell.model}</span>
              <span>{cell.value.toFixed(3)}</span>
            </div>
            <p className="mt-1 text-sm opacity-85">{cell.perturbation}</p>
            <p className="mt-2 text-xs opacity-75">{cell.rationale}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
