import re
import aiohttp
import asyncio
from datetime import datetime
from textblob import TextBlob
from urllib.parse import urlparse
from .constants import CREDIBLE_SOURCES, FAKE_NEWS_SOURCES, SENSATIONAL_KEYWORDS

async def extract_urls_from_text(text):
    """Extract URLs from text"""
    url_pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w\.-]*\??[/\w\.-=&%]*'
    return re.findall(url_pattern, text)

async def get_domain_from_url(url):
    """Extract domain from URL"""
    try:
        parsed_url = urlparse(url)
        return parsed_url.netloc.lower()
    except:
        return None

async def is_credible_source(domain):
    """Check if domain is from a credible source"""
    if not domain:
        return False
    
    domain_lower = domain.lower()
    
    # Check against credible sources
    for credible_source in CREDIBLE_SOURCES:
        if credible_source in domain_lower:
            return True
    
    # Check against fake news sources
    for fake_source in FAKE_NEWS_SOURCES:
        if fake_source in domain_lower:
            return False
    
    return None  # Unknown source

async def analyze_sentiment(text):
    """Analyze text sentiment"""
    blob = TextBlob(text)
    return {
        "polarity": blob.sentiment.polarity,
        "subjectivity": blob.sentiment.subjectivity
    }

async def extract_article_info(url):
    """Simplified article info extraction without newspaper3k"""
    try:
        # For now, just return basic info without full article parsing
        # In a production system, you might want to use a different library
        # or implement custom parsing
        return {
            "url": url,
            "domain": await get_domain_from_url(url),
            "success": True,
            "note": "Full article parsing disabled due to dependency issues"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

async def check_sensational_language(text):
    """Check for sensational language patterns"""
    text_lower = text.lower()
    sensational_count = 0
    
    for keyword in SENSATIONAL_KEYWORDS:
        if keyword in text_lower:
            sensational_count += 1
    
    return sensational_count

async def make_async_request(url, headers=None, params=None):
    """Make asynchronous HTTP request"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                return await response.json()
    except Exception as e:
        return {"error": str(e)}

async def fetch_html(url):
    """Fetch HTML content from URL"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    return await response.text()
                return None
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None