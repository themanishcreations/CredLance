import { AppShell } from "@/components/app-shell";
import { InsightCharts } from "@/components/insight-charts";
import { ScoreRing } from "@/components/score-ring";
import { Card } from "@/components/ui/card";

export default function DashboardPage() {
  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Verification Dashboard</h1>
        <p className="mt-2 text-muted-foreground">Monitor freelancer authenticity, market fit, risk, and hiring recommendations.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-3">
        <Card><ScoreRing score={84} label="Avg Credibility" /></Card>
        <Card><ScoreRing score={19} label="Risk Exposure" /></Card>
        <Card><ScoreRing score={76} label="Pricing Fit" /></Card>
      </div>
      <div className="mt-6"><InsightCharts /></div>
    </AppShell>
  );
}
