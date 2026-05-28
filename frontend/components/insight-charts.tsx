"use client";

import { Area, AreaChart, CartesianGrid, PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const radar = [
  { metric: "Resume", score: 78 },
  { metric: "GitHub", score: 84 },
  { metric: "Portfolio", score: 73 },
  { metric: "Pricing", score: 69 },
  { metric: "Comms", score: 82 },
  { metric: "Risk", score: 76 }
];

const trend = [
  { week: "W1", score: 62 },
  { week: "W2", score: 68 },
  { week: "W3", score: 75 },
  { week: "W4", score: 81 }
];

export function InsightCharts() {
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="h-80 rounded-lg border bg-background p-4">
        <p className="mb-3 text-sm font-semibold">Verification Radar</p>
        <ResponsiveContainer width="100%" height="90%">
          <RadarChart data={radar}>
            <PolarGrid />
            <PolarAngleAxis dataKey="metric" />
            <Radar dataKey="score" stroke="#7c6ff7" fill="#7c6ff7" fillOpacity={0.35} />
            <Tooltip />
          </RadarChart>
        </ResponsiveContainer>
      </div>
      <div className="h-80 rounded-lg border bg-background p-4">
        <p className="mb-3 text-sm font-semibold">Candidate Quality Trend</p>
        <ResponsiveContainer width="100%" height="90%">
          <AreaChart data={trend}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="week" />
            <YAxis />
            <Tooltip />
            <Area dataKey="score" stroke="#14b8a6" fill="#14b8a6" fillOpacity={0.22} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
