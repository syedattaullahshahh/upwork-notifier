"""
Stealth Chrome Driver Setup for Upwork Scraping

Uses undetected-chromedriver to bypass Cloudflare and bot detection.
Based on techniques from successful Upwork scrapers:
- roperi/UpworkScraper
- gasparian/upwork_parsing
"""

import logging
import time
import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import ChromeOptions
from selenium.webdriver.chrome.service import Service

logger = logging.getLogger(__name__)


class StealthDriver:
    """
    Creates and manages a stealth Chrome driver that bypasses bot detection.
    
    Key techniques:
    - Uses undetected-chromedriver (patches webdriver flags)
    - Real Chrome binary (not headless initially)
    - Random delays between actions
    - Full page load waits
    """

    def __init__(self, chrome_versions=None, max_attempts=3, headless=False):
        """
        Args:
            chrome_versions: List of Chrome versions to try (default: [130, 129, 128])
            max_attempts: Max retry attempts per version
            headless: Whether to run headless (set True for production)
        """
        self.chrome_versions = chrome_versions or [130, 129, 128, 127]
        self.max_attempts = max_attempts
        self.headless = headless
        self.driver = None

    def create(self):
        """
        Create a stealth Chrome driver with retry logic.
        
        Returns:
            Chrome WebDriver instance or None if all attempts fail
        """
        for attempt in range(self.max_attempts):
            for chrome_version in self.chrome_versions:
                logger.info(f"Trying Chrome version {chrome_version}, attempt {attempt + 1}/{self.max_attempts}")
                try:
                    options = uc.ChromeOptions()
                    options.headless = self.headless
                    
                    # Additional stealth options
                    options.add_argument("--disable-blink-features=AutomationControlled")
                    options.add_argument("--no-sandbox")
                    options.add_argument("--disable-dev-shm-usage")
                    options.add_argument("--disable-gpu")
                    
                    driver = uc.Chrome(options=options, version_main=chrome_version)
                    self.driver = driver
                    logger.info(f"Successfully created stealth driver with Chrome {chrome_version}")
                    return driver
                    
                except Exception as e:
                    logger.error(f"Failed to create driver with Chrome {chrome_version}: {e}")
                    continue
        
        logger.error(f"All {self.max_attempts} attempts failed for all Chrome versions")
        return None

    def close(self):
        """Close the driver safely."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Driver closed successfully")
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None

    def __enter__(self):
        return self.create()

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def get_driver_with_retry(chrome_versions=None, max_attempts=3, headless=False):
    """
    Factory function to get a stealth driver with retry logic.
    
    Args:
        chrome_versions: List of Chrome versions to try
        max_attempts: Max retry attempts per version
        headless: Whether to run headless
        
    Returns:
        Chrome WebDriver instance or None
    """
    stealth = StealthDriver(chrome_versions, max_attempts, headless)
    return stealth.create()
