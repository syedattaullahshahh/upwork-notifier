# Upwork Job Notifier

A multi-agent system that monitors Upwork for job postings matching your criteria and sends notifications via email or Telegram.

## Architecture

- **Orchestrator**: Hermes Agent (this system)
- **Research Agent**: Monitors Upwork structure, tests scraper updates
- **Coding Agent**: Maintains scraper, notification pipeline
- **Scraper**: Uses `undetected-chromedriver` to bypass Cloudflare

## Setup

```bash
pip install -r requirements.txt
cp config/settings.py.example config/settings.py
# Edit config/settings.py with your criteria and notification settings
```

## Usage

```bash
python main.py --scrape  # Run once
python main.py --daemon  # Run as daemon with scheduled checks
```

## Features

- Cloudflare bypass using undetected-chromedriver
- Stealth scrolling (mimics human behavior)
- SQLite deduplication
- Email/Telegram notifications
- Configurable job criteria
- Multi-agent orchestration

## Project Structure

```
├── config/          # Configuration files
├── src/             # Source code
│   ├── scraper/     # Web scraping
│   ├── database/    # SQLite operations
│   ├── notifications/  # Email/Telegram
│   └── scheduler/   # Cron jobs
├── agents/          # Research & Coding agents
└── tests/           # Test suite
```

## Disclaimer

This project is for educational purposes. Scraping Upwork may violate their Terms of Service. Use at your own risk.
