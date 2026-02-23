from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.routes import url

app = FastAPI(title="Encurtador de URL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(url.router)

# Serve o frontend estático
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")