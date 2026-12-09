# Deployment checklist

## Local verification

```bash
pip install -r requirements-dev.txt
python -m pytest -q
node --check public/assets/app.js
python -m uvicorn app:app --port 8000
```

Verify the root page, `/api/health`, custom documents, comparison, and the 17-chapter map. The release uses Python 3.12 for Vercel and GitHub Actions. Python 3.13 is also tested locally.

## GitHub and Vercel

1. Create a new GitHub repository named `RAG-Studio-AI`; do not initialize it with a separate README if using a local Git push.
2. Push this directory to its `main` branch. Avoid uploading `.env`, `.venv`, caches, or secrets. Review the Actions result.
3. Import the repository in Vercel using the FastAPI preset and repository root. Public hosting needs no secrets. The deployment uses the offline retrieval engine.
4. Verify `/api/health` returns `{"status":"ok"}`, the app loads its assets, and a sample question returns citations. Inspect function and build logs. Enable rate limits where appropriate. Do not treat local test results as proof of live deployment success.

## Operating notes

See `SECURITY.md`. The offline engine is extractive. Optional real model integrations are local-only in this release. Browser state resets on refresh; documents are not persisted. A verified live URL must come from Vercel after a successful deployment.

## v2 frontend build

The project now uses a FastAPI app with a Vite React island build. `vercel.json` invokes `npm install --no-audit --no-fund && npm run build` before packaging. Ensure Node 22 and the required Python runtime are available. Do not deploy the unbuilt fallback as if it were the complete React release. Preview and verify `/`, `/api/health`, document queries, both visual components, mobile layout and exports before promotion. The public demo continues to disable paid API access. A package lock should be created and checked in after the first successful npm installation; use `npm ci` in CI once it exists.
