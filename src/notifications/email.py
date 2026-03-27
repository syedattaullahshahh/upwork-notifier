"""
Email Notifications using Himalaya CLI

Himalaya is a CLI email client available in the agent's skills.
"""

import logging
import subprocess
from typing import List, Dict

logger = logging.getLogger(__name__)


class EmailNotifier:
    """
    Sends email notifications using himalaya CLI.
    
    Requires himalaya to be installed and configured.
    """

    def __init__(self, recipients: List[str], from_addr: str = None):
        """
        Args:
            recipients: List of email addresses to send to
            from_addr: From address (optional)
        """
        self.recipients = recipients
        self.from_addr = from_addr

    def send(self, subject: str, body: str) -> bool:
        """
        Send an email.
        
        Args:
            subject: Email subject
            body: Email body (plain text)
            
        Returns:
            True if sent successfully
        """
        if not self.recipients:
            logger.warning("No email recipients configured")
            return False

        for recipient in self.recipients:
            try:
                self._send_single(recipient, subject, body)
            except Exception as e:
                logger.error(f"Failed to send email to {recipient}: {e}")
                return False
        
        return True

    def _send_single(self, to: str, subject: str, body: str):
        """Send email to a single recipient."""
        # Build himalaya command
        cmd = [
            "himalaya",
            "send",
            "--to", to,
            "--subject", subject,
        ]
        
        if self.from_addr:
            cmd.extend(["--from", self.from_addr])
        
        # Use envelope-from if specified
        # Body is piped via stdin
        result = subprocess.run(
            cmd,
            input=body,
            text=True,
            capture_output=True,
            timeout=30
        )
        
        if result.returncode != 0:
            raise Exception(f"himalaya failed: {result.stderr}")
        
        logger.info(f"Email sent to {to}")

    def format_jobs_email(self, jobs: List[Dict]) -> tuple:
        """
        Format jobs into an email subject and body.
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            Tuple of (subject, body)
        """
        if not jobs:
            return ("[Upwork Notifier] No new jobs", "No new jobs found matching your criteria.")
        
        subject = f"[Upwork Notifier] {len(jobs)} new job(s) matching your criteria"
        
        body_lines = [
            f"Hi,",
            f"",
            f"Found {len(jobs)} new job(s) since your last check:",
            f"",
        ]
        
        for i, job in enumerate(jobs, 1):
            body_lines.extend([
                f"{i}. {job.get('job_title', 'Unknown Title')}",
                f"   URL: {job.get('job_url', 'N/A')}",
                f"   Budget: {job.get('budget', 'N/A')} | Rate: {job.get('hourly_rate', 'N/A')}",
                f"   Proposals: {job.get('job_proposals', 0)} | Posted: {job.get('posted_date', 'N/A')}",
                f"",
            ])
        
        body_lines.extend([
            f"---",
            f"Best,",
            f"Upwork Notifier Bot",
        ])
        
        return subject, "\n".join(body_lines)


def send_job_notification(recipients: List[str], jobs: List[Dict]) -> bool:
    """
    Convenience function to send job notification email.
    
    Args:
        recipients: Email addresses
        jobs: List of job dictionaries
        
    Returns:
        True if sent successfully
    """
    notifier = EmailNotifier(recipients)
    subject, body = notifier.format_jobs_email(jobs)
    return notifier.send(subject, body)
