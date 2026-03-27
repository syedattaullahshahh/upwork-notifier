"""
Telegram Notifications

Sends notifications via Telegram Bot API.
"""

import logging
import requests
from typing import List, Dict

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """
    Sends Telegram notifications via Bot API.
    """

    def __init__(self, bot_token: str, chat_ids: List[str]):
        """
        Args:
            bot_token: Telegram bot token from @BotFather
            chat_ids: List of chat IDs to send to
        """
        self.bot_token = bot_token
        self.chat_ids = chat_ids
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    def send(self, text: str, parse_mode: str = "Markdown") -> bool:
        """
        Send a message to configured chats.
        
        Args:
            text: Message text
            parse_mode: "Markdown" or "HTML"
            
        Returns:
            True if sent successfully
        """
        if not self.bot_token:
            logger.warning("No Telegram bot token configured")
            return False
        
        if not self.chat_ids:
            logger.warning("No Telegram chat IDs configured")
            return False

        success = True
        for chat_id in self.chat_ids:
            try:
                self._send_single(chat_id, text, parse_mode)
            except Exception as e:
                logger.error(f"Failed to send Telegram message to {chat_id}: {e}")
                success = False
        
        return success

    def _send_single(self, chat_id: str, text: str, parse_mode: str):
        """Send message to a single chat."""
        url = f"{self.api_url}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }
        
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info(f"Telegram message sent to {chat_id}")

    def format_jobs_telegram(self, jobs: List[Dict]) -> str:
        """
        Format jobs into a Telegram message.
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            Formatted message text
        """
        if not jobs:
            return "🔍 *No new jobs found* matching your criteria."
        
        lines = [
            f"📢 *Upwork Notifier*",
            f"",
            f"Found *{len(jobs)}* new job(s):",
            f"",
        ]
        
        for i, job in enumerate(jobs, 1):
            title = job.get('job_title', 'Unknown')
            url = job.get('job_url', '')
            budget = job.get('budget', 'N/A')
            rate = job.get('hourly_rate', 'N/A')
            proposals = job.get('job_proposals', 0)
            posted = job.get('posted_date', 'N/A')
            
            lines.append(f"{i}. [{title}]({url})")
            lines.append(f"   💰 Budget: {budget} | Rate: {rate}")
            lines.append(f"   📊 Proposals: {proposals} | Posted: {posted}")
            lines.append("")
        
        lines.append("—")
        lines.append("_Upwork Notifier Bot_")
        
        return "\n".join(lines)


def send_telegram_notification(bot_token: str, chat_ids: List[str], jobs: List[Dict]) -> bool:
    """
    Convenience function to send job notification via Telegram.
    
    Args:
        bot_token: Telegram bot token
        chat_ids: Chat IDs
        jobs: List of job dictionaries
        
    Returns:
        True if sent successfully
    """
    notifier = TelegramNotifier(bot_token, chat_ids)
    message = notifier.format_jobs_telegram(jobs)
    return notifier.send(message)
