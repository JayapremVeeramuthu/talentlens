"""
TalentLens – FastAPI Application Entry Point
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from config import init_firebase
from routes import admin, jobs, upload, candidates, analytics

# ── Initialize Firebase on startup ─────────────────────────────────────────────
init_firebase()

# ── Create FastAPI app ─────────────────────────────────────────────────────────
app = FastAPI(
    title       = "TalentLens API",
    description = "AI Resume Analyzer & Smart Candidate Selection System",
    version     = "1.0.0",
    docs_url    = "/api/docs",
    redoc_url   = "/api/redoc",
)

# ── CORS Middleware ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── API Routers ────────────────────────────────────────────────────────────────
app.include_router(admin.router)
app.include_router(jobs.router)
app.include_router(upload.router)
app.include_router(candidates.router)
app.include_router(analytics.router)

# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/health", tags=["System"])
async def health():
    return {"status": "ok", "app": "TalentLens", "version": "1.0.0"}

# ── Serve Frontend Static Files ────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

if os.path.exists(FRONTEND_DIR):
    # Mount static assets
    static_dir = os.path.join(FRONTEND_DIR, "static")
    if os.path.exists(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    # Serve HTML pages
    @app.get("/", response_class=FileResponse)
    async def serve_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    @app.get("/{page}.html", response_class=FileResponse)
    async def serve_page(page: str):
        path = os.path.join(FRONTEND_DIR, f"{page}.html")
        if os.path.exists(path):
            return FileResponse(path)
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

    # Catch-all route for client-side routing (SPA)
    @app.get("/{full_path:path}", response_class=FileResponse)
    async def serve_spa(full_path: str):
        # Don't serve API routes as HTML
        if full_path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "Not Found"})
        
        # Check if file exists in frontend directory
        file_path = os.path.join(FRONTEND_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        
        # Default to index.html for client-side routing
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
