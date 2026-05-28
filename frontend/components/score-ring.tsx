export function ScoreRing({ score, label }: { score: number; label: string }) {
  const color = score >= 75 ? "text-emerald-500" : score >= 55 ? "text-amber-500" : "text-red-500";
  return (
    <div className="flex items-center gap-3">
      <div className="relative grid h-20 w-20 place-items-center rounded-full border bg-muted">
        <span className={`text-2xl font-bold ${color}`}>{score}</span>
      </div>
      <div>
        <p className="text-sm font-semibold">{label}</p>
        <p className="text-xs text-muted-foreground">Confidence-weighted score</p>
      </div>
    </div>
  );
}
