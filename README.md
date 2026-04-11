# Corpus Mind Weave

Knowledge OS is a document-backed chat app with a local ingestion API.

## What is wired up

- PDF, HTML, and text ingestion through a small Python backend
- LlamaIndex-based document chunking
- Frontend upload and chat pages that fall back to demo data if the backend is offline

## Run it locally

1. Start the backend:

```bash
cd corpus-mind-weave
python backend/app.py
```

2. Start the frontend in another terminal:

```bash
cd corpus-mind-weave
npm run dev
```

## Environment

The Vite dev server proxies `/api` to `http://127.0.0.1:8000`, so the upload and chat pages can call the backend without extra CORS setup.

## Notes

- The upload UI accepts PDF, HTML, and TXT files.
- If `pypdf` is missing, PDF ingestion will show a clear error until the dependency is installed.
