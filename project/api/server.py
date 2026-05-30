import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.chat import router as chat_router
from api.history import router as history_router
from api.tasks import router as tasks_router
from api.analytics import router as analytics_router
from config import APP_NAME, VERSION

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="Task Priority Chatbot API — chat, tasks, history, analytics",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(history_router)
app.include_router(tasks_router)
app.include_router(analytics_router)


@app.get("/", tags=["health"])
def health():
    return {"status": "ok", "app": APP_NAME, "version": VERSION}


@app.get("/routes", tags=["health"])
def list_routes():
    return [
        {"path": r.path, "methods": list(r.methods)}
        for r in app.routes
        if hasattr(r, "methods")
    ]
