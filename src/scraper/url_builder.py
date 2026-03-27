"""
URL Builder for Upwork Job Search

Constructs public search URLs from configurable criteria.
User's original URL:
https://www.upwork.com/nx/search/jobs/?amount=500-999,1000-4999,5000-&client_hires=1-9&contractor_tier=1,2&hourly_rate=10-&payment_verified=1&proposals=0-4,5-9&q=mobile%20app%20development&t=0,1
"""

from urllib.parse import urlencode, quote


class URLBuilder:
    """Builds Upwork job search URLs from criteria."""

    BASE_URL = "https://www.upwork.com/nx/search/jobs/"

    def __init__(self, criteria: dict):
        """
        Args:
            criteria: Dict with Upwork search parameters
        """
        self.criteria = criteria

    def build(self) -> str:
        """Build the full search URL."""
        params = {}

        if self.criteria.get("query"):
            params["q"] = quote(self.criteria["query"])

        if self.criteria.get("amount"):
            params["amount"] = self.criteria["amount"]

        if self.criteria.get("payment_verified"):
            params["payment_verified"] = self.criteria["payment_verified"]

        if self.criteria.get("client_hires"):
            params["client_hires"] = self.criteria["client_hires"]

        if self.criteria.get("contractor_tier"):
            params["contractor_tier"] = self.criteria["contractor_tier"]

        if self.criteria.get("hourly_rate"):
            params["hourly_rate"] = self.criteria["hourly_rate"]

        if self.criteria.get("proposals"):
            params["proposals"] = self.criteria["proposals"]

        if self.criteria.get("t"):
            params["t"] = self.criteria["t"]

        query_string = urlencode(params)
        return f"{self.BASE_URL}?{query_string}"

    def __repr__(self):
        return f"URLBuilder({self.criteria})"


def build_search_url(criteria: dict) -> str:
    """Convenience function to build search URL."""
    return URLBuilder(criteria).build()
