import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  data: { model: string; bias_score: number }[];
};

export function BiasBarChart({ data }: Props) {
  return (
    <div className="rounded-[28px] bg-white/90 p-6 shadow-panel">
      <h3 className="font-display text-lg font-bold text-ink">Model Bias Comparison</h3>
      <div className="mt-4 h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="4 4" vertical={false} />
            <XAxis dataKey="model" tick={{ fill: "#0f172a", fontSize: 12 }} interval={0} angle={-12} textAnchor="end" height={54} />
            <YAxis tick={{ fill: "#0f172a", fontSize: 12 }} domain={[0, "dataMax + 0.1"]} />
            <Tooltip cursor={{ fill: "rgba(15, 23, 42, 0.04)" }} />
            <Bar dataKey="bias_score" fill="#ff6b35" radius={[10, 10, 0, 0]} maxBarSize={56} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
