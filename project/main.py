import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router
from config import APP_NAME, VERSION
import database  # Initialize SQLite on startup

app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description=(
        "Production-grade Task Priority AI — "
        "NLP extraction, adaptive ML scoring, feedback learning, analytics."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
