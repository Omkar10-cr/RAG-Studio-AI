# RAG Studio AI

**Live website:** [https://rag-studio-ai.vercel.app](https://rag-studio-ai.vercel.app)

[![CI](https://github.com/Omkar10-cr/RAG-Studio-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/Omkar10-cr/RAG-Studio-AI/actions/workflows/tests.yml) · [Live application](https://rag-studio-ai.vercel.app) · [Course source](https://github.com/langchain-ai/rag-from-scratch)

A Python knowledge workbench inspired by Lance Martin's **Learn RAG From Scratch** course. Explore retrieval-augmented generation with your own documents, inspect the retrieval trace, switch among 14 strategies and compare their answers. The 17-part course map links to the original video timestamps.

**No API key is necessary for the offline demo.** It uses local feature hashing, BM25, extractive answers and deterministic query transformations. For actual LLM generation and semantic embeddings, configure the optional LangChain/OpenAI integration.

## Quick start

Requires Python 3.12 (deployment target); local tests also run on Python 3.13. From the extracted project directory:

```bash
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. A fictional sample corpus loads automatically. Click Add documents to paste text or upload TXT, Markdown, CSV, JSON or text-based PDF files. Select a strategy and ask a question. See the passages, citations, transformed queries, and pipeline stages in the retrieval inspector. Use Compare strategies to compare up to four approaches.

Example questions:

- How many annual leave days do employees receive?
- Compare RAG fusion and HyDE.
- What is the refund policy? (Try Query construction with `category:Support`.)
- What are the latest news headlines? (Try Corrective RAG with web fallback enabled.)

## Optional AI and external retrieval

Install the LangChain provider and copy `.env.example` to `.env` (do not commit secrets):

```bash
pip install -r requirements-ai.txt
```

Set `OPENAI_API_KEY`, optionally `OPENAI_MODEL` and `OPENAI_EMBEDDING_MODEL`. Restart with:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --env-file .env
```

Choose OpenAI / LangChain in the app. The provider creates semantic embeddings and generates query transformations, answers and relevance/grounding judgments. Online calls may incur charges. The application sends the document text being embedded, queries, and evidence passages to the configured provider. Do not upload confidential material unless you have permission and an appropriate data agreement.

For optional web correction, set `TAVILY_API_KEY` and enable Web fallback in the UI. Only the question is sent to Tavily, and only if local evidence remains insufficient. No source or category filter is bypassed. For optional neural ColBERT, install `requirements-colbert.txt` in a compatible local Python environment, set `ENABLE_COLBERT=true`, and select the ColBERT option. This downloads a pretrained model and can require substantial memory; it is not recommended for a serverless deployment. Neural ColBERT, OpenAI and Tavily integrations require external setup and have not been exercised with live credentials in the delivered build.

## Course-to-code map

| # | Timestamp | Course concept | Implementation |
|---|---|---|---|
| 1 | 00:00:00 | Overview | UI trace and `run_rag` pipeline |
| 2 | 00:05:53 | Indexing | `Index`, paragraph splitting, overlapping chunks, embeddings |
| 3 | 00:10:40 | Retrieval | Hybrid BM25/vector ranking in `Index.rank` |
| 4 | 00:15:52 | Generation | `answer_from`, source IDs, optional LLM |
| 5 | 00:22:14 | Multi-query | Alternative queries, deduplicated results |
| 6 | 00:28:20 | RAG fusion | Reciprocal rank fusion in `merge` |
| 7 | 00:33:57 | Decomposition | Subquestion retrieval and merged evidence |
| 8 | 00:40:31 | Step-back | Broad conceptual query plus original query |
| 9 | 00:47:24 | HyDE | LLM hypothetical passage; offline query-expansion approximation |
| 10 | 00:52:07 | Routing | Document-category routing |
| 11 | 00:59:08 | Query construction | Validated category and filename filters; no arbitrary SQL |
| 12 | 01:05:05 | Multi-representation | Parent summaries and smaller passage representations |
| 13 | 01:11:39 | RAPTOR | Educational hierarchical cosine clustering with extractive summaries |
| 14 | 01:19:19 | ColBERT | Hashed-token MaxSim approximation; optional neural reranker |
| 15 | 01:26:32 | CRAG | Grade, rewrite, retrieve again, optionally search and abstain |
| 16 | 01:44:09 | Adaptive RAG | Route, grade retrieval, grade answer, bounded retry |
| 17 | 02:12:02 | Future of RAG | Direct long-context baseline vs retrieval |

The implementation is original and follows the published curriculum, transcript and reference repository rather than reproducing the instructor's notebooks. It is not an exact reimplementation of every research paper. In particular, the RAPTOR tree is simplified; adaptive control flow uses ordinary Python rather than LangGraph; metadata construction covers document search rather than text-to-SQL; the long-context comparison is a fixed 12,000-character baseline. Offline answer extraction is not generative AI. The course map is available inside the application.

## Architecture

```text
Browser (HTML/CSS/JS, documents in tab memory)
     |
     v
FastAPI: /api/ask, /api/compare, /api/extract
     |
     v
Document splitting + index (in-memory, per request)
     |
     v
Query transformation / routing / filtering
     |
     v
Hybrid retrieval / fusion / tree / reranking
     |
     v
Optional evidence correction + bounded verification
     |
     v
Extractive or LangChain answer + source citations + trace
```

```text
ragstudio/core.py          Retrieval, providers and strategy engine
ragstudio/api.py           Validation, PDF extraction and API endpoints
public/index.html          Workspace UI
public/assets/style.css           Responsive interface
public/assets/app.js              Browser interactions and API client
tests/test_rag.py          Automated backend tests
.github/workflows/tests.yml  GitHub Actions test workflow
main.py                   ASGI entry point
```

API documentation: http://127.0.0.1:8000/api/docs

## Tests

```bash
pip install pytest httpx
python -m pytest -q
```

The tests cover every strategy in offline mode, filtering, routing, fallback and citations, API validation, invalid PDF handling, a custom document and comparison. The browser can be exercised locally by uploading a custom text document and asking a question. The GitHub Actions workflow runs the offline tests on every push and pull request.

## Hosting and limitations

This is a local-first educational web application. It does not create accounts or persist data; refreshing the page loads the demo corpus again. Indexes are built per request. The workspace is capped at 20 documents and 100,000 characters; PDFs at 4 MB and 100 pages. Scanned PDFs need OCR elsewhere. Online mode requires network access and provider credentials. Source scores are strategy-specific, not probabilities, and cited-source coverage is not an accuracy score. Comparison timings share an index/cache and are not controlled benchmarks.

### Vercel deployment

This package includes the documented `app.py` entry point, `.python-version`, Vercel configuration and CDN-compatible static asset paths. Import the GitHub repository into Vercel, choose the FastAPI framework, leave the root directory at the repository root, and deploy. No API key is required. The frontend build command is configured in `vercel.json`. Check `/api/health`, then upload a test document and ask a question.

Public Vercel hosting is intentionally offline-model-only: OpenAI, Tavily and neural ColBERT remain disabled even if keys are present. The browser transmits documents to the server to process each request; they are not written to a database or retained by application code. This is an educational demo, not a confidential enterprise document service. For private production workloads, implement authenticated access, distributed rate limiting, upload isolation, data-retention policies and provider spending limits. Workspaces are limited to 300 passages.

See `DEPLOYMENT.md` for verification steps and `SECURITY.md` for the threat model.

## References

- [freeCodeCamp course, Lance Martin](https://youtu.be/sVcwVQRHIc8)
- [Official LangChain companion repository](https://github.com/langchain-ai/rag-from-scratch)
- [Course transcript mirror](https://my.infocaptor.com/hub/summaries/freecodecamp-org/learn-rag-from-scratch-python-ai-tutorial-from-a-langchain-engineer-sVcwVQRHIc8)

This project is independent and is not an official LangChain or freeCodeCamp product. The included demonstration documents are fictional.

## v2.0 — React component integration and interface upgrade

The original FastAPI retrieval engine and 14 strategies remain intact. The dashboard now supports two independent React islands: a responsive animated hero (`BeamsBackground`) and an optional scroll-based visual introduction (`InkwellScrollComic`). The main dashboard uses the existing accessible HTML/JavaScript workflow, so the backend can still run without Node or an API key.

| Path | Purpose |
| --- | --- |
| `components/ui/` | Reusable shadcn-compatible TSX components |
| `lib/utils.ts` | `cn()` class merging utility |
| `styles/globals.css` | Tailwind v4 theme and component utilities |
| `frontend/enhancements.tsx` | React island mounting and Poppins imports |
| `public/assets/style.css` | Existing dashboard styles, including the v2 visual theme |
| `components.json` | shadcn registry, component and style paths |
| `tsconfig.json` | Strict TypeScript configuration with `@/*` aliases |

### Full frontend build

Use Node.js 22.12 or newer and Python 3.12. Direct dependencies are pinned except Vite, which uses a supported 7.3 patch range for security fixes. Run these commands from the repository root:

```bash
npm install
npm run build
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

Open `http://localhost:8000`. The build bundles React, Motion, Tailwind and Poppins into `public/assets/enhancements.js` and `public/assets/enhancements.css`. Before the npm build, the static dashboard remains usable with a CSS beams effect and text guide. The actual React animation and comic require the build. TypeScript's `@/components/ui/*` import points to the repository-root `components/ui` folder. This convention makes components portable and gives the shadcn CLI a consistent destination; it is not required by React itself.

To initialize shadcn from scratch in a different React/Vite/TypeScript project, run `npm create vite@latest my-app -- --template react-ts`, install `tailwindcss @tailwindcss/vite`, configure `@/` aliases in Vite and TypeScript, then run `npx shadcn@latest init`. This repository already includes its configuration, so do not reinitialize it blindly. Use `npx shadcn@latest add button` to add components, review the generated files and rebuild. See https://ui.shadcn.com/docs/installation/vite.

### Additional functionality

- Search the knowledge base, retrieval sources and all 17 course chapters.
- Filter retrieved passages to cited sources; copy answers or export Markdown research reports.
- Export strategy comparisons and session history as JSON. History retains up to 50 results in the current tab; document contents and results are not written to browser storage.
- Track lesson completion and motion preference in browser local storage. Clear history from the history tab.
- Pause the beams effect or use the operating system's reduced-motion preference. The supplied comic is mounted only while its guide panel is open.

The beams component uses React hooks, Motion, Canvas 2D and `cn`, no context provider or stock images. It accepts `className`, `children`, `intensity` and `paused`. The supplied comic uses six purpose-built WebP assets at the original `kedhar-components.pages.dev` address, rather than arbitrary stock photos which would break its layered geometry. The guide requests those images and its specialized fonts only when opened; external asset availability and reuse rights must be checked before redistribution. The built frontend includes self-hosted Poppins, and the unbuilt fallback uses Google Fonts when available.

### Validation and deployment

```bash
python -m pytest -q
npm run typecheck
npm run check:legacy
```

Vercel uses the FastAPI framework and the build command in `vercel.json`. Deploy a preview before promoting a production release. If local package registry access is blocked, run the full npm build in a network-enabled environment and generate/commit `package-lock.json` for reproducible CI. Paid model features remain disabled on public Vercel hosting. The React integration requires no API key.
