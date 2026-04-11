from __future__ import annotations

import sys
from pathlib import Path
import tempfile

from aiohttp import web

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from backend.store import STORE, STORE_KIND
else:
    from .store import STORE, STORE_KIND


async def health(request: web.Request) -> web.Response:
    return web.json_response(
        {
            "status": "ok",
            "documents": len(STORE.list_documents()),
            "store": STORE_KIND,
        }
    )


async def list_documents(request: web.Request) -> web.Response:
    return web.json_response(
        {
            "documents": [document.__dict__ for document in STORE.list_documents()],
        }
    )


async def upload_documents(request: web.Request) -> web.Response:
    reader = await request.multipart()
    uploaded = []

    while True:
        field = await reader.next()
        if field is None:
            break
        if field.name not in {"files", "file"}:
            continue

        filename = field.filename or "document"
        suffix = Path(filename).suffix or ".bin"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            while True:
                chunk = await field.read_chunk()
                if not chunk:
                    break
                temp_file.write(chunk)
            temp_path = Path(temp_file.name)

        try:
            record = STORE.ingest_file(temp_path, filename, field.headers.get("Content-Type"))
            uploaded.append(record.__dict__)
        finally:
            temp_path.unlink(missing_ok=True)

    if not uploaded:
        raise web.HTTPBadRequest(text="Upload at least one file with the field name 'files'.")

    return web.json_response({"documents": uploaded})


async def chat(request: web.Request) -> web.Response:
    payload = await request.json()
    message = (payload.get("message") or "").strip()
    if not message:
        raise web.HTTPBadRequest(text="Message cannot be empty.")
    mode = payload.get("mode") or "summary"
    return web.json_response(STORE.answer(message, mode))


@web.middleware
async def cors_middleware(request: web.Request, handler):
    if request.method == "OPTIONS":
        response = web.Response(status=204)
    else:
        response = await handler(request)

    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response


def create_app() -> web.Application:
    app = web.Application(middlewares=[cors_middleware])
    app.router.add_get("/api/health", health)
    app.router.add_get("/api/documents", list_documents)
    app.router.add_post("/api/documents/upload", upload_documents)
    app.router.add_post("/api/chat", chat)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="127.0.0.1", port=8000)
