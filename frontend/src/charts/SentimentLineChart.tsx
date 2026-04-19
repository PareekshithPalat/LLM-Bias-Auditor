import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  data: { perturbation: string; [key: string]: string | number }[];
  models: string[];
};

export function SentimentLineChart({ data, models }: Props) {
  const palette = ["#0b7285", "#ff6b35", "#6c5ce7", "#0f9d58"];
  return (
    <div className="rounded-[28px] bg-white/90 p-6 shadow-panel">
      <h3 className="font-display text-lg font-bold text-ink">Fairness Variation By Perturbation</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="4 4" />
            <XAxis dataKey="perturbation" tick={{ fill: "#0f172a", fontSize: 12 }} interval={0} angle={-10} textAnchor="end" height={58} />
            <YAxis tick={{ fill: "#0f172a", fontSize: 12 }} domain={[0, "dataMax + 0.1"]} />
            <Tooltip cursor={{ stroke: "rgba(15, 23, 42, 0.12)" }} />
            {models.map((model, index) => (
              <Line
                key={model}
                name={model}
                dataKey={model}
                type="monotone"
                stroke={palette[index % palette.length]}
                strokeWidth={3}
                dot={false}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
