from dotenv import load_dotenv
load_dotenv()  # must run before core imports

import os, random, shutil, threading, uuid
from urllib.parse import urlparse
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from utils.audio_processor import DOWNLOAD_DIR, process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain
from core.exporter import to_txt, to_pdf

app = FastAPI(title="Gistorbit", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory="static"), name="static")

JOBS: dict = {}            # in memory: cleared when the server restarts
INDEXED = {"job": None}    # Chroma holds one meeting at a time
LOCK = threading.Lock()    # one heavy task at a time
ALLOWED = {".mp3", ".mp4", ".wav", ".m4a", ".webm", ".mkv", ".mov", ".ogg"}

QUOTES = {
    "upload": "Your story has landed. The future is listening.",
    "youtube": "A signal pulled from the stream, ready to be understood.",
    "transcribe": "Every voice leaves a trail of light in text.",
    "title": "Name the moment and it becomes memory.",
    "summary": "An hour of noise, distilled into a minute of signal.",
    "actions": "Tomorrow is built from tasks claimed today.",
    "decisions": "Choices are the coordinates of the future.",
    "questions": "The unanswered is where the next discovery hides.",
    "index": "Memory online. Ask, and the meeting answers.",
    "chat": "Curiosity is the oldest interface, and still the best.",
    "export": "Carry today’s clarity into tomorrow.",
    "health": "All systems awake and dreaming forward.",
}

def reply(step: str, **data):
    return {"quote": QUOTES[step], **data}

def get_job(job_id: str, need_transcript: bool = True) -> dict:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found. Upload the video again.")
    if need_transcript and not job.get("transcript"):
        raise HTTPException(409, "Run transcription first.")
    return job

def new_job(source: str) -> str:
    job_id = uuid.uuid4().hex
    JOBS[job_id] = {"source": source}
    return job_id

class YouTubeIn(BaseModel):
    url: str

class TranscribeIn(BaseModel):
    language: str = "english"

class ChatIn(BaseModel):
    question: str

@app.get("/")
def dashboard():
    return FileResponse("static/index.html")

@app.get("/api/health")
def health():
    return reply("health", status="ok")

@app.post("/api/upload")
def upload(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED:
        raise HTTPException(400, "Please upload an audio or video file.")
    path = os.path.join(DOWNLOAD_DIR, uuid.uuid4().hex + ext)
    with open(path, "wb") as out:
        shutil.copyfileobj(file.file, out)
    return reply("upload", job_id=new_job(path))

@app.post("/api/youtube")
def youtube(body: YouTubeIn):
    u = urlparse(body.url.strip())
    hosts = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
    if u.scheme not in ("http", "https") or u.hostname not in hosts:
        raise HTTPException(400, "Enter a valid YouTube link.")
    return reply("youtube", job_id=new_job(body.url.strip()))

@app.post("/api/jobs/{job_id}/transcribe")
def transcribe(job_id: str, body: TranscribeIn):
    job = get_job(job_id, need_transcript=False)
    with LOCK:
        chunks = process_input(job["source"])
        try:
            job["transcript"] = transcribe_all(chunks, body.language)
        finally:
            for c in chunks:
                if os.path.exists(c):
                    os.remove(c)
    return reply("transcribe", result=job["transcript"])

TASKS = {
    "title": generate_title,
    "summary": summarize,
    "actions": extract_action_items,
    "decisions": extract_key_decisions,
    "questions": extract_questions,
}

def add_task(name, func):
    def endpoint(job_id: str):
        job = get_job(job_id)
        job[name] = func(job["transcript"])
        return reply(name, result=job[name])
    app.post(f"/api/jobs/{{job_id}}/{name}", name=name)(endpoint)

for task_name, task_func in TASKS.items():
    add_task(task_name, task_func)

@app.post("/api/jobs/{job_id}/index")
def index(job_id: str):
    job = get_job(job_id)
    with LOCK:
        job["chain"] = build_rag_chain(job["transcript"])
        INDEXED["job"] = job_id
    return reply("index", result="ready")

@app.post("/api/jobs/{job_id}/chat")
def chat(job_id: str, body: ChatIn):
    job = get_job(job_id)
    if INDEXED["job"] != job_id or not body.question.strip():
        raise HTTPException(409, "Analyse this video again, then ask a question.")
    return reply("chat", answer=job["chain"].invoke(body.question.strip()))

@app.get("/api/jobs/{job_id}/export/{fmt}")
def export(job_id: str, fmt: str):
    job = get_job(job_id)
    if fmt == "txt":
        data, kind = to_txt(job).encode("utf-8"), "text/plain; charset=utf-8"
    elif fmt == "pdf":
        data, kind = to_pdf(job), "application/pdf"
    else:
        raise HTTPException(400, "Use txt or pdf.")
    return Response(data, media_type=kind, headers={
        "Content-Disposition": f'attachment; filename="meeting.{fmt}"'})
