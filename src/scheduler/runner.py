"""
Scheduler Runner for Periodic Job Scraping

Runs the scraper on a configurable schedule.
"""

import logging
import time
import signal
import sys
from datetime import datetime
from typing import Callable

logger = logging.getLogger(__name__)


class SchedulerRunner:
    """
    Runs the scraper on a schedule.
    
    Uses a simple loop with configurable interval.
    Handles graceful shutdown on SIGINT/SIGTERM.
    """

    def __init__(self, interval_hours: float = 1.0):
        """
        Args:
            interval_hours: Hours between scrape runs
        """
        self.interval_seconds = interval_hours * 3600
        self.running = False
        self.scrape_func = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False

    def set_scrape_function(self, func: Callable):
        """Set the function to run on each scrape."""
        self.scrape_func = func

    def run(self):
        """
        Run the scheduler loop.
        
        Calls scrape_func every interval_seconds.
        """
        self.running = True
        logger.info(f"Scheduler started. Running every {self.interval_seconds/3600:.1f} hours.")
        
        while self.running:
            try:
                logger.info(f"Starting scheduled scrape at {datetime.now()}")
                
                if self.scrape_func:
                    result = self.scrape_func()
                    if result:
                        logger.info("Scrape completed successfully")
                    else:
                        logger.warning("Scrape returned no results")
                else:
                    logger.error("No scrape function configured!")
                    break
                
            except Exception as e:
                logger.error(f"Error during scrape: {e}", exc_info=True)
            
            # Sleep with interrupt checking
            logger.info(f"Next scrape in {self.interval_seconds/3600:.1f} hours...")
            
            slept = 0
            while slept < self.interval_seconds and self.running:
                time.sleep(min(60, self.interval_seconds - slept))  # Check every minute
                slept += 60
        
        logger.info("Scheduler stopped")

    def stop(self):
        """Stop the scheduler."""
        self.running = False


def run_scheduled(interval_hours: float, scrape_func: Callable):
    """
    Convenience function to run a scrape function on a schedule.
    
    Args:
        interval_hours: Hours between runs
        scrape_func: Function to call for each scrape
    """
    runner = SchedulerRunner(interval_hours)
    runner.set_scrape_function(scrape_func)
    runner.run()
