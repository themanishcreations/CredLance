"use client";

import { useState } from "react";
import { FileUp, Loader2, MessageSquareText, Sparkles } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { ScoreRing } from "@/components/score-ring";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api } from "@/services/api";

export default function AnalysisPage() {
  const [resume, setResume] = useState<any>(null);
  const [communication, setCommunication] = useState<any>(null);
  const [portfolio, setPortfolio] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [candidateName, setCandidateName] = useState("");
  const [proposal, setProposal] = useState("Hi, I can deliver this in two milestones with a clear timeline, GitHub proof, and weekly demos.");
  const [portfolioUrl, setPortfolioUrl] = useState("https://dribbble.com");

  async function handleResume(file?: File) {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      setResume(await api.resume(file, candidateName));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Resume analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function analyzeCommunication() {
    setLoading(true);
    setError("");
    try {
      setCommunication(await api.communication(proposal));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Communication analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function analyzePortfolio() {
    setLoading(true);
    setError("");
    try {
      setPortfolio(await api.portfolio(portfolioUrl));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Portfolio analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-6 flex items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Candidate Analysis</h1>
          <p className="mt-2 text-muted-foreground">Upload a resume, analyze communication quality, and feed the final hiring report.</p>
        </div>
        {loading && <Loader2 className="h-5 w-5 animate-spin text-primary" />}
      </div>
      {error && <div className="mb-5 rounded-md border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-500">{error}</div>}
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <input
            className="mb-3 h-10 w-full rounded-md border bg-background px-3 text-sm"
            placeholder="Freelancer name"
            value={candidateName}
            onChange={(event) => setCandidateName(event.target.value)}
          />
          <label className="flex min-h-48 cursor-pointer flex-col items-center justify-center rounded-md border border-dashed p-8 text-center">
            <FileUp className="mb-3 h-8 w-8 text-primary" />
            <span className="font-medium">Upload PDF or DOCX resume</span>
            <span className="mt-1 text-sm text-muted-foreground">Skills, roles, education, certifications, and seniority are extracted.</span>
            <input className="hidden" type="file" accept=".pdf,.docx,.txt" onChange={(event) => handleResume(event.target.files?.[0])} />
          </label>
          {resume && (
            <div className="mt-5 space-y-4">
              <ScoreRing score={resume.experience_score} label={resume.seniority_estimate} />
              <p className="font-medium">{resume.candidate_name}</p>
              <p className="text-sm text-muted-foreground">{resume.ai_skill_summary}</p>
              <div className="flex flex-wrap gap-2">{resume.skills.map((skill: string) => <span className="rounded-full bg-muted px-3 py-1 text-xs" key={skill}>{skill}</span>)}</div>
            </div>
          )}
        </Card>
        <Card>
          <div className="mb-3 font-semibold">Portfolio Analyzer</div>
          <input className="h-10 w-full rounded-md border bg-background px-3 text-sm" value={portfolioUrl} onChange={(event) => setPortfolioUrl(event.target.value)} />
          <Button className="mt-3" onClick={analyzePortfolio}><Sparkles className="h-4 w-4" /> Analyze portfolio</Button>
          {portfolio && (
            <div className="mt-5 grid gap-4 sm:grid-cols-3">
              <ScoreRing score={portfolio.creativity_score} label="Creativity" />
              <ScoreRing score={portfolio.commercial_readiness_score} label="Commercial" />
              <ScoreRing score={portfolio.ux_quality_score} label="UX Quality" />
            </div>
          )}
        </Card>
        <Card>
          <div className="mb-3 flex items-center gap-2 font-semibold"><MessageSquareText className="h-4 w-4 text-primary" /> Communication Analysis</div>
          <textarea className="min-h-44 w-full rounded-md border bg-background p-3 text-sm" value={proposal} onChange={(event) => setProposal(event.target.value)} />
          <Button className="mt-3" onClick={analyzeCommunication}><Sparkles className="h-4 w-4" /> Analyze proposal</Button>
          {communication && (
            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              <ScoreRing score={communication.professionalism_score} label="Professionalism" />
              <ScoreRing score={communication.clarity_score} label="Clarity" />
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
