import aiohttp
import asyncio
from app.utils.helpers import extract_urls_from_text, get_domain_from_url, is_credible_source, extract_article_info
from app.utils.constants import CREDIBLE_SOURCES, FAKE_NEWS_SOURCES

class SourceVerifier:
    def __init__(self):
        self.credible_sources = CREDIBLE_SOURCES
        self.fake_news_sources = FAKE_NEWS_SOURCES
    
    async def verify_source(self, text):
        """Verify the credibility of sources in the text"""
        urls = await extract_urls_from_text(text)
        source_analysis = []
        
        for url in urls:
            domain = await get_domain_from_url(url)
            credibility = await is_credible_source(domain)
            
            # Get basic article info
            article_info = await extract_article_info(url)
            
            source_analysis.append({
                "url": url,
                "domain": domain,
                "credibility": credibility,
                "article_info": article_info
            })
        
        return source_analysis
    
    async def calculate_source_score(self, source_analysis):
        """Calculate a score based on source credibility"""
        if not source_analysis:
            return 0.5  # Neutral score if no sources found
        
        credible_count = 0
        total_sources = len(source_analysis)
        
        for source in source_analysis:
            if source["credibility"] is True:
                credible_count += 1
            elif source["credibility"] is False:
                credible_count -= 1
        
        # Normalize score between 0 and 1
        return max(0, min(1, (credible_count / total_sources + 1) / 2))