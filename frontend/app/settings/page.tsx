import { AppShell } from "@/components/app-shell";
import { Card } from "@/components/ui/card";

export default function SettingsPage() {
  return (
    <AppShell>
      <div className="mb-6">
        <h1 className="text-3xl font-semibold tracking-tight">Settings</h1>
        <p className="mt-2 text-muted-foreground">Configure integrations, auth, storage, model providers, and team policies.</p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {[
          ["Authentication", "Clerk Auth protects app access and user identity."],
          ["Storage", "Supabase Storage stores secure resume uploads and report artifacts."],
          ["AI Providers", "OpenAI, DeepSeek, HuggingFace, OCR.Space, Microlink, and ScreenshotOne are environment-driven."],
          ["Deployment", "Vercel frontend and Railway/Render backend are supported by the included environment map."]
        ].map(([title, body]) => (
          <Card key={title}>
            <h2 className="font-semibold">{title}</h2>
            <p className="mt-2 text-sm text-muted-foreground">{body}</p>
          </Card>
        ))}
      </div>
    </AppShell>
  );
}
