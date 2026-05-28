"use client";

import { useState } from "react";
import { Calculator, Loader2 } from "lucide-react";
import { AppShell } from "@/components/app-shell";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { currencies, formatMoney } from "@/lib/utils";
import { api } from "@/services/api";
import { useCurrency } from "@/store/use-currency";

export default function PricingPage() {
  const { currency, setCurrency } = useCurrency();
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ expected_rate: 55, country: "India", project_type: "AI web platform", experience_years: 5 });

  async function analyze() {
    setLoading(true);
    setError("");
    try {
      setResult(await api.pricing({ ...form, currency }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Pricing analysis failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Pricing Insights</h1>
        <p className="mt-2 text-muted-foreground">Benchmark freelancer rates with country, project type, experience, and multi-currency conversion.</p>
      </div>
      <div className="grid gap-5 lg:grid-cols-[420px_1fr]">
        <Card className="space-y-3">
          <input className="h-10 w-full rounded-md border bg-background px-3 text-sm" type="number" value={form.expected_rate} onChange={(event) => setForm({ ...form, expected_rate: Number(event.target.value) })} />
          <select className="h-10 w-full rounded-md border bg-background px-3 text-sm" value={currency} onChange={(event) => setCurrency(event.target.value)}>
            {currencies.map((code) => <option key={code}>{code}</option>)}
          </select>
          <input className="h-10 w-full rounded-md border bg-background px-3 text-sm" value={form.country} onChange={(event) => setForm({ ...form, country: event.target.value })} />
          <input className="h-10 w-full rounded-md border bg-background px-3 text-sm" value={form.project_type} onChange={(event) => setForm({ ...form, project_type: event.target.value })} />
          <input className="h-10 w-full rounded-md border bg-background px-3 text-sm" type="number" value={form.experience_years} onChange={(event) => setForm({ ...form, experience_years: Number(event.target.value) })} />
          <Button onClick={analyze} disabled={loading}>{loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Calculator className="h-4 w-4" />} Calculate fair range</Button>
        </Card>
        <Card>
          {error && <div className="mb-4 rounded-md border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-500">{error}</div>}
          {result ? (
            <div>
              <p className="text-sm text-muted-foreground">Market status</p>
              <h2 className="mt-1 text-4xl font-semibold">{result.status}</h2>
              <p className="mt-4 text-lg">{formatMoney(result.fair_min, result.currency)} - {formatMoney(result.fair_max, result.currency)}</p>
              <p className="mt-3 text-sm text-muted-foreground">{result.recommendation}</p>
              <div className="mt-4 rounded-md border bg-muted/30 p-3 text-sm">
                <p><span className="text-muted-foreground">Prediction source:</span> {result.prediction_source}</p>
                {result.model_version && <p><span className="text-muted-foreground">Model:</span> {result.model_version}</p>}
                {result.fallback_reason && <p className="text-amber-500"><span className="text-muted-foreground">Fallback:</span> {result.fallback_reason}</p>}
              </div>
              {result.feature_drivers?.length > 0 && (
                <div className="mt-4">
                  <p className="mb-2 text-sm font-medium">Feature drivers</p>
                  <div className="flex flex-wrap gap-2">
                    {result.feature_drivers.map((driver: string) => (
                      <span key={driver} className="rounded-full bg-muted px-3 py-1 text-xs text-muted-foreground">{driver}</span>
                    ))}
                  </div>
                </div>
              )}
              <div className="mt-5 grid gap-2 sm:grid-cols-3">
                {Object.entries(result.converted).map(([code, value]) => <div key={code} className="rounded-md border p-3 text-sm"><span className="text-muted-foreground">{code}</span><p className="font-medium">{value as string}</p></div>)}
              </div>
            </div>
          ) : (
            <p className="text-muted-foreground">Run pricing analysis to see fair ranges across USD, INR, EUR, GBP, AED, CAD, AUD, SGD, and JPY.</p>
          )}
        </Card>
      </div>
    </AppShell>
  );
}
