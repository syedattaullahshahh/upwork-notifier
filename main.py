#!/usr/bin/env python3
"""
Upwork Job Notifier - Main Entry Point

Usage:
    python main.py --scrape      # Run a single scrape
    python main.py --daemon     # Run as daemon with scheduled checks
    python main.py --test       # Test driver setup
"""

import argparse
import logging
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import JOB_CRITERIA, NOTIFICATIONS, SCRAPING, CHROME, DATABASE
from src.scraper.url_builder import build_search_url
from src.scraper.crawler import UpworkCrawler
from src.scraper.parser import parse_job_details
from src.database.jobs import JobDatabase
from src.notifications.email import send_job_notification
from src.notifications.telegram import send_telegram_notification
from src.scheduler.runner import run_scheduled


def setup_logging():
    """Setup logging configuration."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.DEBUG,
        format='[%(levelname)s] %(name)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "upwork_notifier.log"),
            logging.StreamHandler()
        ]
    )


def scrape_once():
    """Run a single scrape operation."""
    logger = logging.getLogger(__name__)
    logger.info("Starting single scrape operation")
    
    # Build search URL
    search_url = build_search_url(JOB_CRITERIA)
    logger.info(f"Search URL: {search_url}")
    
    # Initialize database
    with JobDatabase(DATABASE["path"]) as db:
        # Initialize crawler
        crawler = UpworkCrawler(SCRAPING)
        
        try:
            # Crawl the search URL
            logger.info("Starting crawler...")
            page_text = crawler.crawl(search_url)
            
            if not page_text:
                logger.error("Failed to crawl page")
                return False
            
            # Get job URLs
            job_urls = crawler.get_job_urls()
            logger.info(f"Found {len(job_urls)} job URLs")
            
            # Parse jobs
            jobs = parse_job_details(page_text, job_urls)
            logger.info(f"Parsed {len(jobs)} jobs")
            
            # Insert new jobs into database
            new_jobs = []
            for job in jobs:
                if db.insert_job(job):
                    new_jobs.append(job)
            
            logger.info(f"Found {len(new_jobs)} new jobs")
            
            # Send notifications for new jobs
            if new_jobs:
                # Email notification
                if NOTIFICATIONS["email"]["enabled"]:
                    recipients = NOTIFICATIONS["email"]["recipients"]
                    if recipients:
                        success = send_job_notification(recipients, new_jobs)
                        logger.info(f"Email notification sent: {success}")
                
                # Telegram notification
                if NOTIFICATIONS["telegram"]["enabled"]:
                    token = NOTIFICATIONS["telegram"]["bot_token"]
                    chats = NOTIFICATIONS["telegram"]["chat_ids"]
                    if token and chats:
                        success = send_telegram_notification(token, chats, new_jobs)
                        logger.info(f"Telegram notification sent: {success}")
                
                # Mark jobs as notified
                job_ids = [j["job_id"] for j in new_jobs]
                db.mark_notified(job_ids)
            
            # Record scrape
            db.record_scrape(len(jobs), len(new_jobs))
            
            return True
            
        finally:
            crawler.close_driver()


def run_daemon():
    """Run as a daemon with scheduled scraping."""
    logger = logging.getLogger(__name__)
    interval = SCRAPING.get("check_interval_hours", 1)
    
    logger.info(f"Starting daemon mode, interval: {interval} hours")
    run_scheduled(interval, scrape_once)


def test_driver():
    """Test the Chrome driver setup."""
    logger = logging.getLogger(__name__)
    logger.info("Testing Chrome driver setup...")
    
    crawler = UpworkCrawler(SCRAPING)
    
    try:
        success = crawler.start_driver()
        if success:
            logger.info("✓ Driver started successfully")
            
            # Try to open a simple page
            crawler.driver.get("https://www.google.com")
            logger.info("✓ Successfully navigated to google.com")
            
            return True
        else:
            logger.error("✗ Failed to start driver")
            return False
    finally:
        crawler.close_driver()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Upwork Job Notifier")
    parser.add_argument("--scrape", action="store_true", help="Run a single scrape")
    parser.add_argument("--daemon", action="store_true", help="Run as daemon")
    parser.add_argument("--test", action="store_true", help="Test driver setup")
    
    args = parser.parse_args()
    
    setup_logging()
    
    if args.test:
        success = test_driver()
        sys.exit(0 if success else 1)
    elif args.scrape:
        success = scrape_once()
        sys.exit(0 if success else 1)
    elif args.daemon:
        run_daemon()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
