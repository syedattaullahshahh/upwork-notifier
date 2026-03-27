## Project Overview

This PR establishes a multi-agent system for monitoring Upwork job postings and sending notifications via email/Telegram.

## Architecture

```
Orchestrator (Hermes)
├── Research Agent → Monitors Upwork structure, tests scraper updates
└── Coding Agent   → Maintains scraper, notification pipeline
```

## What's Included

### Core Components
- **Stealth Chrome Driver** (`src/scraper/driver.py`) - Uses `undetected-chromedriver` to bypass Cloudflare
- **URL Builder** (`src/scraper/url_builder.py`) - Constructs search URLs from criteria
- **Crawler** (`src/scraper/crawler.py`) - Implements stealth scrolling (PAGE_DOWN technique)
- **Parser** (`src/scraper/parser.py`) - Extracts job data from rendered HTML
- **SQLite Database** (`src/database/jobs.py`) - Deduplication and job history
- **Notifications** - Email (Himalaya) and Telegram support
- **Scheduler** (`src/scheduler/runner.py`) - Periodic scraping

### Key Design Decisions

1. **No Login Required** - Uses public search URLs directly
2. **Undetected-Chromedriver** - Bypasses Cloudflare without proxy rotation
3. **Human-like Scrolling** - Uses PAGE_DOWN keys instead of scrollIntoView
4. **Deduplication** - SQLite tracks seen jobs to avoid duplicates

## Job Criteria (Default)

From your search URL:
- Query: mobile app development
- Budget: $500+
- Payment verified, 1-9 hires
- Rising/Top rated talent
- $10+/hr, 0-9 proposals

## Next Steps (PRs to follow)

1. **Test stealth driver** - Verify Cloudflare bypass
2. **Implement parser** - Adapt to actual Upwork HTML structure  
3. **Setup notifications** - Configure email/Telegram
4. **Add cron job** - Scheduled scraping
5. **Implement agents** - Full agent communication

## Reference

Based on successful approaches from:
- https://github.com/roperi/UpworkScraper (42 stars)
- https://github.com/gasparian/upwork_parsing

## Plan Document

See PLAN.md for full project plan.
