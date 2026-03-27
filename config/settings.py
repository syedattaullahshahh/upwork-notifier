"""
Configuration for Upwork Job Notifier
"""

# Job Search Criteria (matches user's Upwork search URL)
JOB_CRITERIA = {
    "query": "mobile app development",
    "amount": "500-999,1000-4999,5000-",  # Budget $500+
    "payment_verified": "1",  # Payment verified clients only
    "client_hires": "1-9",  # 1-9 hires
    "contractor_tier": "1,2",  # Rising talent + Top rated
    "hourly_rate": "10-",  # $10+/hr
    "proposals": "0-4,5-9",  # Low competition
    "t": "0,1",  # Fixed price + Hourly
}

# Notification Settings
NOTIFICATIONS = {
    "email": {
        "enabled": True,
        "recipients": ["your-email@example.com"],
    },
    "telegram": {
        "enabled": False,
        "bot_token": "",  # Bot token from @BotFather
        "chat_ids": [],  # Your Telegram chat IDs
    },
}

# Scraping Settings
SCRAPING = {
    "check_interval_hours": 1,  # How often to check for new jobs
    "scroll_pause": 2,  # Seconds between scrolls
    "page_load_timeout": 30,  # Seconds to wait for page load
    "max_scroll_attempts": 12,  # Max page-down presses to load all jobs
    "verification_pause": 10,  # Seconds to wait for Cloudflare verification
}

# Chrome Driver Settings
CHROME = {
    "versions": [130, 129, 128, 127],  # Chrome versions to try
    "max_attempts": 3,
    "headless": False,  # Set True for production (with display)
}

# Database
DATABASE = {
    "path": "data/jobs.db",
}

# Logging
LOGGING = {
    "level": "DEBUG",
    "file": "logs/upwork_notifier.log",
}
