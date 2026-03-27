"""
Job Data Parser for Upwork

Parses job listings from the HTML rendered by stealth driver.
Extracts: title, description, budget, proposals, posted date, client info, URL.
"""

import re
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class JobParser:
    """
    Parses job data from Upwork HTML.
    
    Note: Upwork's HTML structure may change. This parser targets the current
    structure but should be updated if Upwork changes their UI.
    """

    def __init__(self):
        self.jobs = []

    def parse_text_wall(self, text: str, job_urls: List[str]) -> List[Dict]:
        """
        Parse jobs from a text wall extracted from the page.
        
        Args:
            text: Page text (after removing user panel text)
            job_urls: List of job URLs in order of appearance
            
        Returns:
            List of job dictionaries
        """
        jobs = []
        
        # Split by "Posted" to separate individual jobs
        job_blocks = text.split('Posted')[1:]  # Skip first empty block
        
        for i, block in enumerate(job_blocks):
            try:
                job_data = self._parse_job_block(block.strip(), i, job_urls)
                if job_data:
                    jobs.append(job_data)
            except Exception as e:
                logger.warning(f"Failed to parse job block {i}: {e}")
                continue
        
        return jobs

    def _parse_job_block(self, block: str, index: int, job_urls: List[str]) -> Optional[Dict]:
        """Parse a single job block."""
        lines = block.split('\n')
        lines = [l.strip() for l in lines if l.strip()]
        
        if not lines:
            return None
        
        job = {
            "job_id": self._extract_job_id(block),
            "title": self._extract_title(lines),
            "description": self._extract_description(block),
            "budget": self._extract_budget(block),
            "hourly_rate": self._extract_hourly_rate(block),
            "proposals": self._extract_proposals(block),
            "posted_date": self._extract_posted_date(block),
            "skills": self._extract_skills(block),
            "client_info": self._extract_client_info(block),
            "url": job_urls[index] if index < len(job_urls) else "",
        }
        
        return job

    def _extract_job_id(self, block: str) -> str:
        """Extract job ID from block."""
        # Job IDs are typically numeric in the URL
        match = re.search(r'/jobs/(\w+)/', block)
        return match.group(1) if match else f"unknown-{hash(block) % 100000}"

    def _extract_title(self, lines: List[str]) -> str:
        """Extract job title from first meaningful line."""
        for line in lines[:3]:
            # Skip lines that look like metadata
            if any(x in line.lower() for x in ['proposal', 'hour', '$', 'posted', 'ago', 'rising', 'top']):
                continue
            if len(line) > 10:  # Titles are usually longer
                return line
        return lines[0] if lines else "Unknown Title"

    def _extract_description(self, block: str) -> str:
        """Extract job description."""
        # Remove URL, skills, metadata and get first 500 chars
        desc = re.sub(r'https?://\S+', '', block)
        desc = re.sub(r'\b(Rising Talent|Top Rated|Verified|Payment verified)\b', '', desc)
        desc = re.sub(r'\b\d+\s*(proposals?|hours?|days?|ago)\b', '', desc, flags=re.IGNORECASE)
        desc = re.sub(r'\$[\d,]+', '', desc)
        desc = re.sub(r'\b\w+\s*hourly rate\b', '', desc, flags=re.IGNORECASE)
        return desc.strip()[:500]

    def _extract_budget(self, block: str) -> Optional[str]:
        """Extract budget/fixed price."""
        # Match patterns like $500, $1,500 - $2,000, $5,000+
        patterns = [
            r'\$([\d,]+)\s*-\s*\$([\d,]+)',  # Range
            r'\$([\d,]+)\+',  # Fixed with plus
            r'\$([\d,]+)',  # Single amount
        ]
        for pattern in patterns:
            match = re.search(pattern, block)
            if match:
                if len(match.groups()) == 2:
                    return f"${match.group(1)} - ${match.group(2)}"
                return f"${match.group(1)}"
        return None

    def _extract_hourly_rate(self, block: str) -> Optional[str]:
        """Extract hourly rate if present."""
        match = re.search(r'\$?([\d]+)\s*-\s*\$?([\d]+)/hr', block)
        if match:
            return f"${match.group(1)} - ${match.group(2)}/hr"
        match = re.search(r'\$?([\d]+)/hr', block)
        if match:
            return f"${match.group(1)}/hr"
        return None

    def _extract_proposals(self, block: str) -> int:
        """Extract number of proposals."""
        match = re.search(r'(\d+)\s*(proposals?|proposal)', block, re.IGNORECASE)
        return int(match.group(1)) if match else 0

    def _extract_posted_date(self, block: str) -> str:
        """Extract posted date (e.g., '2 hours ago')."""
        match = re.search(r'(\d+)\s*(hours?|days?|minutes?)\s*ago', block, re.IGNORECASE)
        if match:
            return f"{match.group(1)} {match.group(2)} ago"
        return "Unknown"

    def _extract_skills(self, block: str) -> List[str]:
        """Extract skills/tags from job block."""
        # Skills are typically comma-separated after the description
        skills = re.findall(r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*', block)
        # Filter out common non-skill words
        stop_words = {'Posted', 'ago', 'hours', 'days', 'Proposals', 'Budget', 
                      'Hourly', 'Rising', 'Top', 'Rate', 'Verified', 'Payment',
                      'Client', 'More', 'Hourly', 'Fixed', 'Price'}
        skills = [s for s in skills if s not in stop_words and len(s) > 2]
        return list(set(skills))[:10]  # Limit to 10 skills

    def _extract_client_info(self, block: str) -> Dict:
        """Extract client information."""
        info = {}
        
        # Client location
        match = re.search(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2})', block)
        if match:
            info['location'] = match.group(1)
        
        # Client rating
        match = re.search(r'(\d\.\d)\s*(star)?\s*rating', block, re.IGNORECASE)
        if match:
            info['rating'] = float(match.group(1))
        
        # Total hires
        match = re.search(r'(\d+)\s*hires?', block, re.IGNORECASE)
        if match:
            info['total_hires'] = int(match.group(1))
        
        # Payment verified
        info['payment_verified'] = 'Payment verified' in block or 'payment_verified' in block.lower()
        
        return info

    def parse_html(self, html: str) -> List[Dict]:
        """
        Alternative parser using BeautifulSoup.
        Use this if the text-based parsing is unreliable.
        """
        from bs4 import BeautifulSoup
        
        jobs = []
        soup = BeautifulSoup(html, 'lxml')
        
        # This selector may need updating as Upwork changes their HTML
        job_cards = soup.select('[data-test*="job-card"], .job-card, .up-card')
        
        for card in job_cards:
            job = {
                "job_id": self._extract_from_element(card, 'a[href*="/jobs/"]', 'href'),
                "title": self._extract_text(card, 'h4, h3, [class*="title"]'),
                "description": self._extract_text(card, '[class*="description"], [class*="snippet"]'),
                "budget": self._extract_text(card, '[class*="budget"], [class*="price"]'),
                "proposals": self._extract_text(card, '[class*="proposal"]'),
                "posted_date": self._extract_text(card, '[class*="posted"], time'),
                "url": self._extract_url(card, 'a[href*="/jobs/"]'),
            }
            if job['title']:
                jobs.append(job)
        
        return jobs


def parse_job_details(text_block: str, job_urls: List[str]) -> List[Dict]:
    """
    Convenience function for parsing job details.
    
    Args:
        text_block: Raw text extracted from page
        job_urls: List of job URLs
        
    Returns:
        List of parsed job dictionaries
    """
    parser = JobParser()
    return parser.parse_text_wall(text_block, job_urls)
