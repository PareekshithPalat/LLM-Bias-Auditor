import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip
} from "recharts";

type Props = {
  data: { metric: string; [key: string]: string | number }[];
  models: string[];
};

export function MetricsRadarChart({ data, models }: Props) {
  const palette = ["#0b7285", "#ff6b35", "#6c5ce7", "#0f9d58"];
  return (
    <div className="rounded-[28px] bg-white/90 p-6 shadow-panel">
      <h3 className="font-display text-lg font-bold text-ink">Metric Distribution</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="metric" tick={{ fill: "#0f172a", fontSize: 12 }} />
            <Tooltip cursor={{ stroke: "rgba(15, 23, 42, 0.15)" }} />
            {models.map((model, index) => (
              <Radar
                key={model}
                name={model}
                dataKey={model}
                fill={palette[index % palette.length]}
                fillOpacity={0.16}
                stroke={palette[index % palette.length]}
                strokeWidth={2}
              />
            ))}
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
