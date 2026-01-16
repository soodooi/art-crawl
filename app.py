#!/usr/bin/env python3
"""
FastAPI web application for Art Collection
"""
import asyncio
from fastapi import FastAPI, Request, HTMLResponse
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uvicorn

from database import Database

# Create app
app = FastAPI(title="Art Collection Crawler")

# Setup templates
templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(parents=True, exist_ok=True)
templates = Jinja2Templates(directory=str(templates_dir))

# Setup static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Initialize database
db = Database()
db.init()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - shows recent artworks"""
    artworks = db.get_recent_artworks(limit=5)
    total_count = db.get_artwork_count()
    downloaded_count = db.get_artwork_count(downloaded=True)

    return templates.TemplateResponse("index.html", {
        "request": request,
        "artworks": artworks,
        "total_count": total_count,
        "downloaded_count": downloaded_count,
        "page_title": "Art Collection"
    })


@app.get("/gallery")
async def gallery(request: Request, limit: int = 50, offset: int = 0):
    """Gallery page - browse all artworks"""
    artworks = db.get_artworks(limit=limit, offset=offset)
    total_count = db.get_artwork_count()

    return templates.TemplateResponse("gallery.html", {
        "request": request,
        "artworks": artworks,
        "total_count": total_count,
        "limit": limit,
        "offset": offset
    })


@app.get("/api/artworks")
async def api_artworks(limit: int = 50, offset: int = 0):
    """API endpoint for artworks"""
    artworks = db.get_artworks(limit=limit, offset=offset)
    return JSONResponse({
        "artworks": artworks,
        "total": db.get_artwork_count(),
        "limit": limit,
        "offset": offset
    })


crawl_lock = asyncio.Lock()


@app.get("/api/crawl", response_class=JSONResponse)
async def api_crawl():
    """Trigger a crawl operation"""
    if crawl_lock.locked():
        return JSONResponse({
            "status": "running",
            "message": "Crawl already in progress"
        })

    async def run_crawl():
        from crawlers.art_crawler import ArtCrawler
        async with crawl_lock:
            crawler = ArtCrawler(db)
            result = await crawler.run()
            return result

    # Run in background
    asyncio.create_task(run_crawl())

    return JSONResponse({
        "status": "started",
        "message": "Crawl started in background"
    })


@app.get("/api/stats")
async def api_stats():
    """Get collection statistics"""
    return {
        "total": db.get_artwork_count(),
        "downloaded": db.get_artwork_count(downloaded=True)
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
