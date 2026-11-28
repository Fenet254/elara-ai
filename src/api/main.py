import json
import os
import re
import threading
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from src.generation.flow import CV_DIR, run_flow, stream_flow
from src.generation.mcp_client import call_tool

app = FastAPI(title="Elara API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


DAILY_LIMIT = int(os.getenv("DAILY_QUESTION_LIMIT", "40"))
usage = {}

LIMIT_EVENT = {
    "done": True,
    "response": "You have reached today's question limit for this visitor. Please come back tomorrow, or reach Fenet through the links at the top.",
    "files": [],
    "options": [],
    "topic": "idle",
    "sources": [],
}


def within_limit(request):
    forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    ip = forwarded or (request.client.host if request.client else "unknown")
    today = time.strftime("%Y-%m-%d")
    entry = usage.get(ip)
    if entry is None or entry["day"] != today:
        entry = {"day": today, "count": 0}
        usage[ip] = entry
    entry["count"] += 1
    return entry["count"] <= DAILY_LIMIT


class ChatRequest(BaseModel):
    query: str
    mode: str = "professional"
    session_id: str = "default"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    return run_flow(req.query, req.mode, req.session_id)


@app.post("/chat/stream")
def chat_stream(req: ChatRequest, request: Request):
    if not within_limit(request):
        return StreamingResponse(iter([json.dumps(LIMIT_EVENT) + "\n"]), media_type="application/x-ndjson")

    def events():
        for item in stream_flow(req.query, req.mode, req.session_id):
            yield json.dumps(item) + "\n"

    return StreamingResponse(
        events(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/downloads/{filename}")
def download(filename: str):
    path = (CV_DIR / filename).resolve()
    if path.parent != CV_DIR.resolve() or path.suffix != ".pdf" or not path.is_file():
        raise HTTPException(status_code=404)
    clean_name = re.sub(r"_[0-9a-f]{8}\.pdf$", ".pdf", path.name)
    return FileResponse(path, media_type="application/pdf", filename=clean_name)


activity_cache = {"at": 0.0, "data": {"events": []}}


@app.get("/activity")
def activity():
    if time.time() - activity_cache["at"] > 600:
        try:
            activity_cache["data"] = json.loads(call_tool("recent_activity", {"limit": 4}))
            activity_cache["at"] = time.time()
        except Exception as error:
            print(f"[mcp error] {type(error).__name__}: {error}", flush=True)
    return activity_cache["data"]


def sync_loop():
    from src.generation import brain
    from src.ingestion import github_sync

    time.sleep(90)
    while True:
        try:
            github_sync.main(rebuild_index=False)
            brain.refresh_brain()
        except (Exception, SystemExit) as error:
            print(f"[sync] {type(error).__name__}: {error}", flush=True)
        time.sleep(float(os.getenv("SYNC_HOURS", "6")) * 3600)


if os.getenv("AUTO_SYNC", "0") == "1":
    threading.Thread(target=sync_loop, daemon=True).start()
