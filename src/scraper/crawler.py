"""
Main Crawler for Upwork Job Scraping

Implements stealth scrolling and Cloudflare bypass.
Based on roperi/UpworkScraper techniques.
"""

import logging
import os
import sys
import time
from datetime import datetime
from typing import Optional, List, Dict

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

logger = logging.getLogger(__name__)


class UpworkCrawler:
    """
    Main crawler that uses stealth techniques to scrape Upwork.
    
    Key stealth features:
    - undetected-chromedriver bypasses Cloudflare
    - PAGE_DOWN scrolling mimics human behavior
    - Random delays between actions
    - Full page load waits (not just networkidle)
    """

    def __init__(self, config: dict):
        """
        Args:
            config: Scraping configuration dict
        """
        self.config = config
        self.driver = None
        self.chrome_versions = config.get("versions", [130, 129, 128, 127])
        self.max_attempts = config.get("max_attempts", 3)
        self.scroll_pause = config.get("scroll_pause", 2)
        self.page_load_timeout = config.get("page_load_timeout", 30)
        self.max_scroll_attempts = config.get("max_scroll_attempts", 12)
        self.verification_pause = config.get("verification_pause", 10)

    def start_driver(self) -> bool:
        """Start the stealth Chrome driver."""
        logger.info("Starting stealth Chrome driver...")
        
        for attempt in range(self.max_attempts):
            for chrome_version in self.chrome_versions:
                try:
                    logger.info(f"Attempting Chrome {chrome_version}, try {attempt + 1}/{self.max_attempts}")
                    options = uc.ChromeOptions()
                    options.headless = False  # Can set True in production with display
                    
                    # Stealth options
                    options.add_argument("--disable-blink-features=AutomationControlled")
                    options.add_argument("--no-sandbox")
                    options.add_argument("--disable-dev-shm-usage")
                    options.add_argument("--disable-gpu")
                    options.add_argument("--disable-extensions")
                    
                    self.driver = uc.Chrome(options=options, version_main=chrome_version)
                    logger.info(f"Driver started successfully with Chrome {chrome_version}")
                    return True
                    
                except Exception as e:
                    logger.error(f"Failed to start with Chrome {chrome_version}: {e}")
                    continue
        
        logger.error("All driver start attempts failed")
        return False

    def close_driver(self):
        """Close the driver safely."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Driver closed")
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None

    def crawl(self, url: str) -> Optional[str]:
        """
        Crawl a URL and return the page text.
        
        Args:
            url: The Upwork search URL to crawl
            
        Returns:
            Page text content or None on failure
        """
        if not self.driver:
            if not self.start_driver():
                return None
        
        try:
            logger.info(f"Navigating to: {url}")
            self.driver.get(url)
            
            # Wait for Cloudflare verification if needed
            logger.info(f"Waiting {self.verification_pause}s for Cloudflare verification...")
            time.sleep(self.verification_pause)
            
            # Wait for page to load
            logger.info("Waiting for page content to load...")
            WebDriverWait(self.driver, self.page_load_timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "footer"))
            )
            
            # Stealth scrolling - uses PAGE_DOWN like human
            logger.info("Performing stealth scrolling...")
            self._stealth_scroll()
            
            # Extract page content
            logger.info("Extracting page content...")
            page_text = self._extract_content()
            
            return page_text
            
        except Exception as e:
            logger.error(f"Crawl failed: {e}")
            return None

    def _stealth_scroll(self):
        """
        Scroll the page using human-like behavior.
        Based on UpworkScraper approach: uses PAGE_DOWN key presses.
        """
        body = self.driver.find_elements(By.XPATH, "/html/body")
        
        if not body:
            logger.warning("Could not find body element for scrolling")
            return
        
        body = body[-1]  # Get last body element
        
        for i in range(self.max_scroll_attempts):
            logger.debug(f"Scroll iteration {i + 1}/{self.max_scroll_attempts}")
            
            # Send PAGE_DOWN key
            body.send_keys(Keys.PAGE_DOWN)
            time.sleep(self.scroll_pause)
            
            # Also scroll via JavaScript to ensure full load
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(self.scroll_pause)
            
            # Check if we've reached the footer (end of content)
            try:
                footer = self.driver.find_element(By.TAG_NAME, "footer")
                if footer.is_displayed():
                    logger.info("Footer detected - reached end of page")
                    break
            except:
                pass

    def _extract_content(self) -> str:
        """Extract the main job listings content."""
        # Try multiple container approaches
        selectors = [
            '/html/body/div[3]/div/div/div/div[2]/div/main/div[3]',  # UpworkScraper approach
            '//div[contains(@class, "job-directory")]',
            '//main[contains(@class, "job-list")]',
            '//section[contains(@class, "jobs")]',
        ]
        
        for xpath in selectors:
            try:
                elements = self.driver.find_elements(By.XPATH, xpath)
                if elements:
                    text = elements[-1].text
                    logger.info(f"Extracted {len(text)} characters from {xpath}")
                    return text
            except Exception as e:
                logger.debug(f"Selector {xpath} failed: {e}")
                continue
        
        # Fallback: get entire page text
        logger.warning("Using full page text fallback")
        return self.driver.find_element(By.TAG_NAME, "body").text

    def get_job_urls(self) -> List[str]:
        """
        Extract all job URLs from the current page.
        
        Returns:
            List of job posting URLs
        """
        try:
            links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/')]")
            urls = []
            
            for link in links:
                href = link.get_attribute("href")
                if href and '/jobs/' in href:
                    # Filter out non-job URLs
                    if 'ontology_skill_uid' not in href and 'search/saved' not in href:
                        # Clean URL to remove tracking params
                        clean_url = href.split('/?')[0] if '/?' in href else href
                        if clean_url not in urls:
                            urls.append(clean_url)
            
            logger.info(f"Found {len(urls)} job URLs")
            return urls
            
        except Exception as e:
            logger.error(f"Failed to extract job URLs: {e}")
            return []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_driver()


def create_crawler(config: dict) -> UpworkCrawler:
    """Factory function to create a crawler."""
    return UpworkCrawler(config)
