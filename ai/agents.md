# Credlance AI Pipeline

Each agent returns strict JSON, a confidence score, and a concise reasoning summary.

1. Resume Agent: parses PDF/DOCX text, extracts skills, education, companies, certifications, tools, job titles, seniority, and experience score.
2. GitHub Agent: analyzes public repositories, language breadth, recency, stars, README/description quality, and architecture maturity.
3. Portfolio Agent: pulls metadata with Microlink, captures screenshots with ScreenshotOne, and can route images to CLIP through HuggingFace.
4. Pricing Agent: uses a local ML ensemble artifact when present. The ensemble combines XGBoost, random forest, ridge regression, TF-IDF NLP features, country/experience features, and heuristic stabilization. If the artifact is missing, it reports heuristic fallback mode.
5. Risk Agent: fuses all analysis into trust score, risk score, authenticity probability, and hiring recommendation.
6. Communication Agent: scores proposal clarity, professionalism, proof signals, and delivery specificity.

Future training path:

- Store anonymized outcomes in PostgreSQL.
- Add Upwork/Freelancer market observations as features.
- Expand XGBoost pricing model with more outcome data and recruiter feedback.
- Add sentence-transformer embeddings for copied project and inflated resume similarity checks.
