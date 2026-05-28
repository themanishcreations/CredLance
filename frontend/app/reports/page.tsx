"use client";

import { useEffect, useState } from "react";
import { Download, Mail, Share2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { ScoreRing } from "@/components/score-ring";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api } from "@/services/api";

export default function ReportsPage() {
  const [reports, setReports] = useState<any[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.reports()
      .then(setReports)
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load reports"));
  }, []);

  function exportPdf() {
    window.print();
  }

  async function shareReport() {
    const url = window.location.href;
    if (navigator.share) {
      await navigator.share({ title: "Credlance reports", url });
      return;
    }
    await navigator.clipboard.writeText(url);
    alert("Report link copied to clipboard.");
  }

  function emailReport() {
    window.location.href = "mailto:?subject=Credlance candidate reports&body=Review the Credlance reports in the app.";
  }

  return (
    <AppShell>
      <div className="mb-6 flex flex-col justify-between gap-4 md:flex-row md:items-center">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">Reports</h1>
          <p className="mt-2 text-muted-foreground">Every checked freelancer is saved here from the local Credlance database.</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={exportPdf}><Download className="h-4 w-4" /> PDF export</Button>
          <Button variant="outline" onClick={shareReport}><Share2 className="h-4 w-4" /> Share</Button>
          <Button onClick={emailReport}><Mail className="h-4 w-4" /> Email</Button>
        </div>
      </div>
      {error && <div className="mb-5 rounded-md border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-500">{error}</div>}
      <div className="grid gap-4">
        {reports.length === 0 && !error && (
          <Card>
            <p className="text-muted-foreground">No freelancers checked yet. Upload a resume in Candidate Analysis and it will appear here.</p>
          </Card>
        )}
        {reports.map((report) => (
          <Card key={report.id} className="grid gap-4 md:grid-cols-[1fr_auto_auto] md:items-center">
            <div>
              <h2 className="font-semibold">{report.name}</h2>
              <p className="text-sm text-muted-foreground">{report.role} · {report.recommendation} · {report.risk} risk</p>
              <p className="mt-1 text-xs text-muted-foreground">Checked {new Date(report.created_at).toLocaleString()}</p>
            </div>
            <ScoreRing score={report.score} label="Credibility" />
            <textarea className="min-h-20 rounded-md border bg-background p-3 text-sm md:w-72" placeholder="Recruiter notes" defaultValue={report.notes ?? ""} />
          </Card>
        ))}
      </div>
    </AppShell>
  );
}
