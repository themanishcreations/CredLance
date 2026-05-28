"use client";

import { useState } from "react";
import { Github, Loader2, Search } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { ScoreRing } from "@/components/score-ring";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api } from "@/services/api";

export default function GithubPage() {
  const [username, setUsername] = useState("vercel");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function analyze() {
    setLoading(true);
    setError("");
    try {
      setResult(await api.github(username));
    } catch (err) {
      setError(err instanceof Error ? err.message : "GitHub analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">GitHub Intelligence</h1>
        <p className="mt-2 text-muted-foreground">Score repository maturity, real contribution signals, language breadth, and technical depth.</p>
      </div>
      <Card>
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Github className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
            <input className="h-10 w-full rounded-md border bg-background pl-10 pr-3 text-sm" value={username} onChange={(event) => setUsername(event.target.value)} />
          </div>
          <Button onClick={analyze} disabled={loading}>{loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />} Analyze</Button>
        </div>
      </Card>
      {error && <div className="mt-5 rounded-md border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-500">{error}</div>}
      {result && (
        <div className="mt-5 grid gap-5 lg:grid-cols-[1fr_1fr]">
          <Card className="grid gap-4 sm:grid-cols-3 lg:grid-cols-1">
            <ScoreRing score={result.github_score} label="GitHub Score" />
            <ScoreRing score={result.engineering_maturity_score} label="Engineering Maturity" />
            <ScoreRing score={result.real_contribution_score} label="Real Contribution" />
          </Card>
          <Card>
            <h2 className="mb-3 font-semibold">Repository Signals</h2>
            <div className="space-y-2">
              {result.repositories.slice(0, 8).map((repo: any) => (
                <div key={repo.name} className="flex items-center justify-between rounded-md border p-3 text-sm">
                  <span>{repo.name}</span>
                  <span className="text-muted-foreground">{repo.language} · {repo.complexity}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
