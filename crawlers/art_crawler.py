#!/usr/bin/env python3
"""
Artwork crawler - Collects art paintings from various sources
"""
import asyncio
import hashlib
import uuid
import httpx
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path
import json

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig


class ArtCrawler:
    """Crawler for collecting artwork images"""

    # Art image sources configuration
    SOURCES = [
        {
            'name': 'The Metropolitan Museum of Art',
            'url': 'https://www.metmuseum.org/art/collection/search',
            'category': 'museum',
            'style': 'various',
            'search_query': 'paintings',
            'item_selector': '.art-card, .card, article',
            'image_selector': 'img, picture source',
            'title_selector': '.card-title, h3, .title',
            'artist_selector': '.artist, .creator, .artist-name'
        },
        {
            'name': 'Art Institute of Chicago',
            'url': 'https://www.artic.edu/collections',
            'category': 'museum',
            'style': 'various',
            'search_query': 'paintings',
            'item_selector': '.m-listing__image, .artwork-item',
            'image_selector': 'img',
            'title_selector': '.m-listing__title, .artwork-title',
            'artist_selector': '.m-listing__artist, .artist-name'
        },
        {
            'name': 'Wikimedia Commons',
            'url': 'https://commons.wikimedia.org/wiki/Category:Paintings',
            'category': 'wiki',
            'style': 'various',
            'item_selector': '.gallery, .thumb',
            'image_selector': 'img',
            'title_selector': '.gallerytext, .thumbcaption'
        }
    ]

    def __init__(self, db, config: Optional[Dict] = None):
        self.db = db
        self.config = config or {}

        # Settings
        self.max_images = self.config.get('max_images', 100)
        self.request_delay = self.config.get('request_delay', 2)
        self.headless = self.config.get('headless', True)

        # Browser config
        self.browser_config = BrowserConfig(
            headless=self.headless,
            viewport_width=1920,
            viewport_height=1080,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        # Stats
        self.stats = {
            'found': 0,
            'downloaded': 0,
            'duplicates': 0,
            'errors': 0
        }

    def _compute_hash(self, content: str) -> str:
        """Compute content hash for deduplication"""
        return hashlib.sha256(content.encode()).hexdigest()

    async def _is_duplicate(self, image_url: str) -> bool:
        """Check if image already exists"""
        content_hash = self._compute_hash(image_url)
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM artworks WHERE image_url = ?", (image_url,))
        result = cursor.fetchone()
        conn.close()
        return result is not None

    async def _download_image(self, image_url: str, artwork_id: str) -> Optional[str]:
        """Download image to local storage"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(image_url, follow_redirects=True)
                if response.status_code == 200:
                    # Determine file extension
                    content_type = response.headers.get('content-type', '')
                    if 'image/jpeg' in content_type:
                        ext = '.jpg'
                    elif 'image/png' in content_type:
                        ext = '.png'
                    elif 'image/webp' in content_type:
                        ext = '.webp'
                    else:
                        ext = '.jpg'

                    # Save file
                    local_path = Path(__file__).parent / "data" / "images"
                    local_path.mkdir(parents=True, exist_ok=True)
                    filename = f"{artwork_id}{ext}"
                    file_path = local_path / filename

                    with open(file_path, 'wb') as f:
                        f.write(response.content)

                    return str(file_path)
        except Exception as e:
            print(f"❌ Failed to download image: {e}")
        return None

    async def crawl_source(self, source: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Crawl a single art source"""
        print(f"🎨 [{source['name']}] Starting crawl...")

        results = []
        crawler_config = CrawlerRunConfig(
            page_timeout=60000,
            remove_overlay_elements=True,
            wait_for_images=False
        )

        try:
            async with AsyncWebCrawler(config=self.browser_config) as crawler:
                # Build search URL if needed
                url = source['url']
                if 'search_query' in source:
                    url = f"{url}?search={source['search_query']}"

                result = await crawler.arun(url=url, config=crawler_config)

                if result.success:
                    # Extract images from result
                    if hasattr(result, 'media') and result.media:
                        images = result.media.get('images', [])
                        for img in images[:self.max_images]:
                            img_url = img.get('src') or img.get('url')
                            if img_url and not await self._is_duplicate(img_url):
                                results.append({
                                    'image_url': img_url,
                                    'title': img.get('alt', ''),
                                    'source_name': source['name'],
                                    'source_url': url,
                                    'category': source.get('category'),
                                    'style': source.get('style')
                                })

                    print(f"   ✅ Found {len(results)} images from {source['name']}")
                else:
                    print(f"   ⚠️ Failed to crawl {source['name']}: {result.error_message}")

        except Exception as e:
            print(f"   ❌ Error crawling {source['name']}: {e}")

        return results

    async def crawl_all_sources(self) -> List[Dict[str, Any]]:
        """Crawl all configured sources"""
        all_artworks = []

        for source in self.SOURCES:
            artworks = await self.crawl_source(source)
            all_artworks.extend(artworks)

            # Rate limiting
            await asyncio.sleep(self.request_delay)

        return all_artworks

    async def save_artworks(self, artworks: List[Dict[str, Any]]) -> int:
        """Save artworks to database and download images"""
        saved_count = 0

        for artwork in artworks:
            try:
                # Generate ID
                artwork_id = str(uuid.uuid4())

                # Insert into database
                self.db.insert_artwork({
                    'id': artwork_id,
                    'title': artwork.get('title', 'Untitled'),
                    'artist': artwork.get('artist'),
                    'image_url': artwork.get('image_url'),
                    'image_thumbnail': artwork.get('thumbnail'),
                    'source_url': artwork.get('source_url'),
                    'source_name': artwork.get('source_name'),
                    'category': artwork.get('category'),
                    'style': artwork.get('style'),
                    'downloaded': 0
                })

                saved_count += 1
                self.stats['found'] += 1

            except Exception as e:
                print(f"❌ Failed to save artwork: {e}")
                self.stats['errors'] += 1

        return saved_count

    async def run(self) -> Dict[str, Any]:
        """Main entry point - run the crawler"""
        start_time = datetime.utcnow()
        print("🚀 Starting art collection crawl...")

        try:
            # Crawl all sources
            artworks = await self.crawl_all_sources()

            # Save to database
            saved = await self.save_artworks(artworks)

            status = 'success'
            errors = None

        except Exception as e:
            status = 'failed'
            errors = str(e)
            saved = 0
            print(f"❌ Crawl failed: {e}")

        end_time = datetime.utcnow()
        duration_ms = int((end_time - start_time).total_seconds() * 1000)

        # Log execution
        self.db.insert_crawl_log({
            'collection_id': None,
            'status': status,
            'images_found': self.stats['found'],
            'images_downloaded': self.stats['downloaded'],
            'errors': [errors] if errors else [],
            'started_at': start_time.isoformat(),
            'completed_at': end_time.isoformat(),
            'duration_ms': duration_ms
        })

        print(f"✅ Art crawl completed in {duration_ms}ms - Found: {self.stats['found']}, Saved: {saved}")

        return {
            'status': status,
            'found': self.stats['found'],
            'saved': saved,
            'duplicates': self.stats['duplicates'],
            'errors': self.stats['errors'],
            'duration_ms': duration_ms
        }


import sqlite3
