# Upwork Job Notifier - Project Plan

## Overview

Build a multi-agent system that monitors Upwork for job postings matching specific criteria and sends notifications via email/Telegram. The system uses `undetected-chromedriver` to bypass Cloudflare protection and scrape public job search URLs without requiring login.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ORCHESTRATOR (Hermes)                        │
│  - Coordinates agents                                             │
│  - Makes final decisions                                          │
│  - Manages notification delivery                                  │
└─────────────────────────────────────────────────────────────────┘
          │                                 │
          ▼                                 ▼
┌─────────────────────┐           ┌─────────────────────┐
│   RESEARCH AGENT    │           │   CODING AGENT      │
│                     │           │                     │
│ - Monitors Upwork   │           │ - Builds scraper    │
│   structure changes  │           │ - Maintains parser  │
│ - Tests new URLs    │           │ - Notification impl │
│ - Updates criteria  │           │ - Cron job setup    │
└─────────────────────┘           └─────────────────────┘
          │                                 │
          └─────────────┬───────────────────┘
                        ▼
              ┌─────────────────────┐
              │   UPWORK SCRAPER    │
              │                     │
              │ - undetected-chrome │
              │ - Public search URLs │
              │ - Stealth scrolling │
              │ - Cloudflare bypass │
              └─────────────────────┘
                        │
                        ▼
              ┌─────────────────────┐
              │   NOTIFICATIONS     │
              │                     │
              │ - Email (himalaya)  │
              │ - Telegram          │
              │ - Configurable      │
              └─────────────────────┘
```

## Tech Stack

- **Python 3.10+**
- **undetected-chromedriver** - Anti-detection Chrome automation
- **Selenium WebDriver** - Browser automation
- **BeautifulSoup4** - HTML parsing
- **SQLite** - Local job database (avoid duplicates)
- **Schedule** - Cron-like job scheduling
- **Himalaya** - Email CLI (already available in skills)
- **Requests** - HTTP handling with proper headers

## Features

### Phase 1: Core Scraper
- [ ] Setup project structure
- [ ] Create stealth Chrome driver configuration
- [ ] Implement Cloudflare bypass using undetected-chromedriver
- [ ] Build job search URL generator from criteria
- [ ] Implement stealth scrolling (mimics human behavior)
- [ ] Parse job data: title, description, budget, proposals, posted date, client info
- [ ] Store jobs in SQLite with deduplication

### Phase 2: Notification System
- [ ] Create notification dispatcher (Email/Telegram)
- [ ] Implement job filtering by criteria
- [ ] Build daily digest format
- [ ] Add new job immediate alerts

### Phase 3: Scheduling & Orchestration
- [ ] Setup cron job for periodic scraping
- [ ] Implement agent communication protocol
- [ ] Add error handling and retries
- [ ] Logging and monitoring

### Phase 4: Stealth & Safety
- [ ] Random delays between requests
- [ ] Browser fingerprint rotation
- [ ] IP rotation preparation (future)
- [ ] Account ban detection and recovery

## Job Criteria (Configurable)

Default search:
```
- Query: mobile app development
- Budget: $500+
- Payment verified: yes
- Client hires: 1-9
- Contractor tier: rising talent (1), top rated (2)
- Hourly rate: $10+
- Proposals: 0-9 (low competition)
- Job type: fixed price + hourly
```

## File Structure

```
upwork-notifier/
├── README.md
├── PLAN.md                    # This file
├── requirements.txt
├── config/
│   └── settings.py           # Job criteria, notification settings
├── src/
│   ├── __init__.py
│   ├── scraper/
│   │   ├── __init__.py
│   │   ├── driver.py         # Stealth Chrome driver setup
│   │   ├── crawler.py        # Main scraping logic
│   │   ├── parser.py         # Job data extraction
│   │   └── url_builder.py    # Search URL construction
│   ├── database/
│   │   ├── __init__.py
│   │   └── jobs.py           # SQLite operations
│   ├── notifications/
│   │   ├── __init__.py
│   │   ├── email.py          # Email notifications
│   │   └── telegram.py       # Telegram notifications
│   └── scheduler/
│       ├── __init__.py
│       └── runner.py         # Cron job runner
├── agents/
│   ├── __init__.py
│   ├── research/
│   │   └── agent.py           # Research agent
│   └── coding/
│       └── agent.py          # Coding agent
├── tests/
│   └── test_scraper.py
└── main.py                   # Entry point
```

## Anti-Detection Strategy

Based on analysis of successful Upwork scrapers (roperi/UpworkScraper, gasparian/upwork_parsing):

1. **undetected-chromedriver** - Patches Chrome's webdriver detection
2. **Real browser behavior** - No headless mode initially, real Chrome binary
3. **Human-like scrolling** - Uses PAGE_DOWN keys, not scrollIntoView
4. **Random delays** - 2-5 seconds between actions
5. **Full page load waits** - Waits for footer/network idle
6. **No API calls** - Uses public search URLs, not internal APIs
7. **Cookie persistence** - Maintains session across runs

## Notification Format

```
Subject: [Upwork Notifier] 5 new jobs matching your criteria

Hi,

Found 5 new jobs since your last check:

1. Senior iOS Developer - $2,000
   https://www.upwork.com/jobs/xxx
   Proposals: 3 | Budget: $2,000 | Posted: 2 hours ago

2. Flutter Mobile App - $1,500
   https://www.upwork.com/jobs/xxx
   Proposals: 5 | Budget: $1,500 | Posted: 5 hours ago

...

Best,
Upwork Notifier Bot
```

## Next Steps

1. Create project structure and push to GitHub
2. Implement stealth Chrome driver (driver.py)
3. Build URL builder from criteria (url_builder.py)
4. Implement crawler with stealth scrolling (crawler.py)
5. Build job parser (parser.py)
6. Setup SQLite database (jobs.py)
7. Implement notifications (email.py, telegram.py)
8. Create scheduler (runner.py)
9. Setup cron job
10. Test with real Upwork data

## References

- https://github.com/roperi/UpworkScraper - Reference implementation
- https://github.com/gasparian/upwork_parsing - Alternative approach
- undetected-chromedriver: https://github.com/ultraquies/undetected-chromedriver
