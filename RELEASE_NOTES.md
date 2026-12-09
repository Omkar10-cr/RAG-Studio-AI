# Release 1.1.0

- Vercel FastAPI entry point and CDN-compatible assets.
- Python 3.12 deployment target and exact direct dependency versions.
- Public offline-only mode; paid and heavyweight providers disabled on Vercel.
- Security response headers, 300-passage cap, oversized-token rejection, and conflicting metadata-scope validation.
- Professional deployment checklist, security guidance, favicon, and automated tests.

Verification: 23 Python tests passed under Python 3.13.5; JavaScript syntax check passed. Live HTTP health check passed locally. Automated Chromium navigation was blocked by the environment administrator, so browser visual/end-to-end verification remains uncompleted. GitHub Actions and Vercel build have not been verified remotely. No live AI-provider or neural ColBERT tests were run. Public use is limited to the educational offline demo.

## 2.0.0 — Interactive workbench

- Added the provided beams and scroll-comic components under `components/ui`, with React, TypeScript, Tailwind and shadcn-compatible paths.
- Poppins typography and a violet/cyan hero; responsive dashboard and motion control.
- Session-only research history, exports, document/source/course search and saved chapter progress.
- Preserved all 14 retrieval strategies, the 17-chapter course and original FastAPI endpoints.
- Local backend tests and TypeScript syntax checks passed. Full frontend dependency resolution, strict typecheck and visual verification depend on a successful network-enabled build.

## 2.0.1

- Align Tailwind CSS and the Tailwind Vite plugin at 4.1.18 to support Vite 7; use the supported Vite 7.3 patch line.
- Publish the complete source and CI workflow to the RAG-Studio-AI repository.
