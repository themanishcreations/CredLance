const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function post<T>(path: string, body: unknown): Promise<T> {
  try {
    const response = await fetch(`${API_URL}/api/v1${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail ?? "Request failed");
    return data;
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(`Cannot reach Credlance API at ${API_URL}. Start the backend first.`);
    }
    throw error;
  }
}

export const api = {
  github: (username: string) => post("/github/analyze", { username }),
  portfolio: (url: string) => post("/portfolio/analyze", { url }),
  pricing: (payload: { expected_rate: number; currency: string; country: string; project_type: string; experience_years: number }) =>
    post("/pricing/analyze", payload),
  communication: (text: string) => post("/communication/analyze", { text }),
  interview: (payload: { role: string; skills: string[]; github_insights?: string[]; portfolio_insights?: string[] }) =>
    post("/interviews/generate", payload),
  report: (payload: unknown) => post("/reports/synthesize", payload),
  reports: async () => {
    try {
      const response = await fetch(`${API_URL}/api/v1/reports`);
      const data = await response.json().catch(() => []);
      if (!response.ok) throw new Error(data.detail ?? "Could not load reports");
      return data;
    } catch (error) {
      if (error instanceof TypeError) {
        throw new Error(`Cannot reach Credlance API at ${API_URL}. Start the backend first.`);
      }
      throw error;
    }
  },
  resume: async (file: File, candidateName?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (candidateName?.trim()) form.append("candidate_name", candidateName.trim());
    try {
      const response = await fetch(`${API_URL}/api/v1/resume/analyze`, { method: "POST", body: form });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail ?? "Resume analysis failed");
      return data;
    } catch (error) {
      if (error instanceof TypeError) {
        throw new Error(`Cannot reach Credlance API at ${API_URL}. Start the backend first.`);
      }
      throw error;
    }
  }
};
