"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, Github, ShieldCheck, WalletCards } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-background">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5">
        <Link href="/" className="flex items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-md bg-primary font-bold text-primary-foreground">C</span>
          <span className="text-lg font-semibold">Credlance</span>
        </Link>
        <div className="hidden items-center gap-6 text-sm text-muted-foreground md:flex">
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/analysis">Analyze</Link>
          <Link href="/pricing">Pricing</Link>
        </div>
        <Button asChild>
          <Link href="/analysis">Analyze Freelancer</Link>
        </Button>
      </nav>
      <section className="mx-auto grid min-h-[calc(100vh-84px)] max-w-7xl items-center gap-10 px-5 pb-20 lg:grid-cols-[1.05fr_.95fr]">
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.55 }}>
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs text-muted-foreground">
            <ShieldCheck className="h-3.5 w-3.5 text-accent" />
            AI verification for serious hiring teams
          </div>
          <h1 className="max-w-4xl text-5xl font-semibold tracking-tight md:text-7xl">Hire Smarter. Detect Fake Talent. Pay Fairly.</h1>
          <p className="mt-6 max-w-2xl text-lg leading-8 text-muted-foreground">
            Credlance uses AI to verify freelancer credibility, analyze GitHub and portfolios, and estimate fair pricing before you hire.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Button size="lg" asChild>
              <Link href="/analysis">
                Analyze Freelancer <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button size="lg" variant="outline" asChild>
              <Link href="/dashboard">View dashboard</Link>
            </Button>
          </div>
        </motion.div>
        <motion.div className="rounded-lg border bg-muted/40 p-4 shadow-soft" initial={{ opacity: 0, scale: 0.97 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.1 }}>
          <div className="grid gap-3">
            {[
              ["Credibility Score", "87", CheckCircle2],
              ["GitHub Maturity", "82", Github],
              ["Pricing Fairness", "Fair", WalletCards],
              ["Risk Level", "Low", ShieldCheck]
            ].map(([label, value, Icon]) => (
              <div key={label as string} className="flex items-center justify-between rounded-md border bg-background p-4">
                <div className="flex items-center gap-3">
                  <Icon className="h-5 w-5 text-primary" />
                  <span className="font-medium">{label as string}</span>
                </div>
                <span className="text-2xl font-semibold">{value as string}</span>
              </div>
            ))}
          </div>
        </motion.div>
      </section>
    </main>
  );
}
