#!/usr/bin/env python3
"""
Database models and operations for art collection
"""
import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "artworks.db"


class Database:
    def __init__(self, db_path: str = str(DB_PATH)):
        self.db_path = db_path
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    def init(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Artworks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS artworks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                artist TEXT,
                description TEXT,
                image_url TEXT NOT NULL,
                image_thumbnail TEXT,
                source_url TEXT,
                source_name TEXT,
                category TEXT,
                style TEXT,
                width INTEGER,
                height INTEGER,
                file_size INTEGER,
                downloaded INTEGER DEFAULT 0,
                local_path TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Collections table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS collections (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                source_url TEXT,
                image_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Crawl logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS crawl_logs (
                id TEXT PRIMARY KEY,
                collection_id TEXT,
                status TEXT,
                images_found INTEGER,
                images_downloaded INTEGER,
                errors TEXT,
                started_at DATETIME,
                completed_at DATETIME,
                duration_ms INTEGER
            )
        """)

        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_artworks_category ON artworks(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_artworks_style ON artworks(style)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_artworks_artist ON artworks(artist)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_artworks_downloaded ON artworks(downloaded)")

        conn.commit()
        conn.close()
        print(f"✅ Database initialized: {self.db_path}")

    def insert_artwork(self, artwork: Dict[str, Any]) -> str:
        """Insert or update artwork"""
        import uuid
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        artwork_id = artwork.get('id', str(uuid.uuid4()))

        cursor.execute("""
            INSERT OR REPLACE INTO artworks
            (id, title, artist, description, image_url, image_thumbnail, source_url,
             source_name, category, style, width, height, file_size, downloaded, local_path, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            artwork_id,
            artwork.get('title'),
            artwork.get('artist'),
            artwork.get('description'),
            artwork.get('image_url'),
            artwork.get('image_thumbnail'),
            artwork.get('source_url'),
            artwork.get('source_name'),
            artwork.get('category'),
            artwork.get('style'),
            artwork.get('width'),
            artwork.get('height'),
            artwork.get('file_size'),
            artwork.get('downloaded', 0),
            artwork.get('local_path'),
            datetime.utcnow().isoformat()
        ))

        conn.commit()
        conn.close()
        return artwork_id

    def get_artworks(self, limit: int = 50, offset: int = 0, downloaded: Optional[bool] = None) -> List[Dict]:
        """Get artworks with optional filter"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if downloaded is None:
            cursor.execute("SELECT * FROM artworks ORDER BY created_at DESC LIMIT ? OFFSET ?", (limit, offset))
        else:
            cursor.execute("SELECT * FROM artworks WHERE downloaded = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                          (1 if downloaded else 0, limit, offset))

        rows = cursor.fetchall()
        conn.close()

        columns = ['id', 'title', 'artist', 'description', 'image_url', 'image_thumbnail',
                   'source_url', 'source_name', 'category', 'style', 'width', 'height',
                   'file_size', 'downloaded', 'local_path', 'created_at', 'updated_at']
        return [dict(zip(columns, row)) for row in rows]

    def get_recent_artworks(self, limit: int = 5) -> List[Dict]:
        """Get most recent artworks (default 5 for test page)"""
        return self.get_artworks(limit=limit)

    def get_artwork_count(self, downloaded: Optional[bool] = None) -> int:
        """Get total artwork count"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if downloaded is None:
            cursor.execute("SELECT COUNT(*) FROM artworks")
        else:
            cursor.execute("SELECT COUNT(*) FROM artworks WHERE downloaded = ?", (1 if downloaded else 0))

        count = cursor.fetchone()[0]
        conn.close()
        return count

    def insert_crawl_log(self, log: Dict[str, Any]):
        """Insert crawl execution log"""
        import uuid
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO crawl_logs
            (id, collection_id, status, images_found, images_downloaded, errors, started_at, completed_at, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            log.get('collection_id'),
            log.get('status'),
            log.get('images_found', 0),
            log.get('images_downloaded', 0),
            json.dumps(log.get('errors', [])),
            log.get('started_at'),
            log.get('completed_at'),
            log.get('duration_ms', 0)
        ))

        conn.commit()
        conn.close()

    def close(self):
        """Close database connection"""
        pass
