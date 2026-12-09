# Security and privacy

RAG Studio AI is a public educational demo, not a secure document vault. Do not upload confidential or regulated information. Request data is processed in memory; the application does not implement persistent document storage, accounts, or a shared knowledge base. Hosting infrastructure may have its own logging and retention policies.

Public Vercel deployments disable paid and heavyweight external model integrations. Local optional online mode sends relevant text to the configured provider. Never commit `.env` files. Use platform-managed credentials and configure provider spend limits for any authenticated private deployment.

Input limits: 20 documents, 100,000 characters, 300 passages, 4 MB and 100 pages per text-based PDF. Requests have schema validation and browser security headers. These checks do not guarantee isolation against malicious PDF decompression or resource exhaustion. Public operators should add rate limits, authentication, monitoring, and hardened parsing before permitting untrusted large-scale usage.

Report vulnerabilities privately via the repository owner's contact channel; avoid posting secrets or sensitive reproduction data publicly.

The v2 client permits inline styles for Motion and the scroll-comic's style updates, but does not permit inline scripts. External asset and font requests are restricted to the explicit component image host and Google Fonts. The comic is opened voluntarily; it does not transmit workspace documents to those hosts. Session history is held in memory and exports are user-initiated. Course completion and motion preference are stored locally; documents and research answers are not persisted in localStorage.
