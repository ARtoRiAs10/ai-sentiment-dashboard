"use client";
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip,
} from "recharts";
import { EmotionDistribution } from "../../types";

export function EmotionRadarChart({ emotions }: { emotions: EmotionDistribution }) {
  const data = Object.entries(emotions).map(([key, value]) => ({
    emotion: key.charAt(0).toUpperCase() + key.slice(1),
    value: Math.round(value * 100),
  }));

  if (data.length === 0) {
    return (
      <div className="rounded-2xl border border-white/10 bg-white/5 p-5 flex items-center justify-center h-[300px]">
        <p className="text-gray-500 text-sm">No emotion data yet</p>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
      <h3 className="mb-4 text-sm font-semibold uppercase tracking-widest text-gray-400">
        Emotion Distribution
      </h3>
      <ResponsiveContainer width="100%" height={260}>
        <RadarChart data={data}>
          <PolarGrid stroke="#ffffff15" />
          <PolarAngleAxis dataKey="emotion" tick={{ fill: "#9ca3af", fontSize: 11 }} />
          <Radar
            name="Emotion"
            dataKey="value"
            stroke="#8b5cf6"
            fill="#8b5cf6"
            fillOpacity={0.25}
            strokeWidth={2}
          />
          <Tooltip
            contentStyle={{ background: "#1e1e2e", border: "1px solid #ffffff20", borderRadius: 8 }}
            formatter={(v: number) => [`${v}%`, "Intensity"]}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
