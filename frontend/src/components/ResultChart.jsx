import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { BarChart3 } from "lucide-react";

export default function ResultChart({ columns, rows }) {
  if (!rows || rows.length < 2 || columns.length < 2) return null;

  // Find the first string/label column and first numeric column
  const labelCol = columns.find((col) =>
    rows.some((r) => isNaN(Number(r[col])) || typeof r[col] === "string" && isNaN(parseFloat(r[col])))
  ) || columns[0];

  const valueCol = columns.find(
    (col) =>
      col !== labelCol &&
      rows.every((r) => r[col] !== null && !isNaN(Number(r[col])))
  );

  if (!valueCol) return null;

  const data = rows.map((r) => ({
    name: String(r[labelCol] ?? "N/A"),
    value: Number(r[valueCol]),
  }));

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden">
      <div className="px-4 py-2.5 border-b border-zinc-800 flex items-center gap-2 text-xs font-medium text-zinc-400">
        <BarChart3 className="w-4 h-4 text-indigo-400" />
        Auto-Generated Visualization ({valueCol} by {labelCol})
      </div>
      <div className="p-4 h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#27272a" />
            <XAxis
              dataKey="name"
              stroke="#a1a1aa"
              tick={{ fontSize: 11 }}
              interval={0}
              angle={-15}
              textAnchor="end"
              height={50}
            />
            <YAxis stroke="#a1a1aa" tick={{ fontSize: 11 }} />
            <Tooltip
              contentStyle={{
                backgroundColor: "#18181b",
                border: "1px solid #3f3f46",
                borderRadius: "8px",
                fontSize: "12px",
              }}
            />
            <Bar dataKey="value" fill="#6366f1" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}