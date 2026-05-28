# Credlance API

Base path: `/api/v1`

- `GET /health`
- `POST /resume/analyze` multipart file upload
- `POST /github/analyze` `{ "username": "octocat" }`
- `POST /portfolio/analyze` `{ "url": "https://example.com" }`
- `POST /pricing/analyze`
- `POST /communication/analyze`
- `POST /interviews/generate`
- `POST /reports/synthesize`

All analysis endpoints return structured JSON with `confidence` and `reasoning_summary` where applicable.
