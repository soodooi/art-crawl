# 🎨 Art Collection Crawler

Beautiful art collection crawler that collects paintings from museums and galleries.

## Features

- 🖼️ Collect artwork images from major museums
- 🔄 Automatic deduplication
- 📊 SQLite database storage
- 🌐 FastAPI web interface
- 🚀 Ready for Railway.app deployment

## Quick Start

### Local Development

```bash
# Install dependencies
cd art-crawler
pip install -r requirements.txt

# Initialize database
python main.py init

# Start web server
python main.py serve

# Open http://localhost:8080
```

### Run Crawler

```bash
# Crawl artworks
python main.py crawl
```

## Deployment to Railway.app

### 1. Push to GitHub

```bash
cd art-crawler
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/art-crawler.git
git push -u origin main
```

### 2. Deploy on Railway

1. Go to [Railway.app](https://railway.app)
2. Login with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your `art-crawler` repository
5. Railway will auto-detect the `Dockerfile`
6. Click "Deploy"

### 3. Access Your App

After deployment, Railway will provide a URL like:
```
https://art-crawler.up.railway.app
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page with recent 5 artworks |
| `/gallery` | GET | Browse all artworks |
| `/api/artworks` | GET | Get artworks list |
| `/api/crawl` | GET | Start crawl operation |
| `/api/stats` | GET | Get collection statistics |

## Project Structure

```
art-crawler/
├── Dockerfile          # Docker build config
├── railway.json        # Railway deployment config
├── requirements.txt    # Python dependencies
├── main.py            # CLI entry point
├── app.py             # FastAPI web server
├── database.py        # SQLite database
├── crawlers/
│   ├── __init__.py
│   └── art_crawler.py # Art collection crawler
├── templates/
│   ├── index.html     # Home page (5 artworks)
│   └── gallery.html   # Gallery page
└── data/
    └── artworks.db    # SQLite database (auto-created)
```

## Configuration

Edit `crawlers/art_crawler.py` to add more art sources:

```python
SOURCES = [
    {
        'name': 'Your Museum',
        'url': 'https://museum.example.com/collection',
        'category': 'museum',
        'style': 'various',
    },
    # Add more sources...
]
```

## License

MIT
