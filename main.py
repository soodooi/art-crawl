#!/usr/bin/env python3
"""
Main entry point - Art Collection Crawler
"""
import asyncio
import argparse
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from database import Database
from crawlers.art_crawler import ArtCrawler


async def run_crawler():
    """Run the art crawler"""
    db = Database()
    db.init()

    crawler = ArtCrawler(db)
    result = await crawler.run()

    print(f"\n📊 Results:")
    print(f"   Status: {result['status']}")
    print(f"   Found: {result['found']}")
    print(f"   Saved: {result['saved']}")
    print(f"   Duration: {result['duration_ms']}ms")


def main():
    parser = argparse.ArgumentParser(
        description='Art Collection Crawler - Collect paintings from museums and galleries',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py crawl        # Run the crawler
  python main.py init         # Initialize database
  python main.py serve        # Start web server
        """
    )

    parser.add_argument('command', choices=['crawl', 'init', 'serve'],
                        help='Command to execute')

    args = parser.parse_args()

    if args.command == 'init':
        db = Database()
        db.init()
        print("✅ Database initialized")

    elif args.command == 'crawl':
        asyncio.run(run_crawler())

    elif args.command == 'serve':
        print("Starting web server...")
        import uvicorn
        from app import app
        uvicorn.run(app, host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
