"""
Twitter/X client stub.
Replace with your preferred Twitter API library (tweepy, twikit, etc.)
or an MCP-based scraper once configured.
"""

import logging

logger = logging.getLogger(__name__)


async def fetch_twitter_ai(topic: str, max_results: int = 20) -> list[dict]:
    """
    Fetch AI-related tweets for the given topic.
    Currently a stub — wire up tweepy or MCP Twitter tool here.
    """
    logger.warning("Twitter client is not yet configured — returning empty list")
    return []
