import aiohttp
import asyncio
import os
from urllib.parse import quote

class GoogleFactCheckAPI:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_FACT_CHECK_API_KEY", "")
        self.base_url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    
    async def search_claims(self, query, language_code="en", max_age_days=730):
        if not self.api_key:
            return {"error": "API key not configured"}
        
        params = {
            "key": self.api_key,
            "query": query,
            "languageCode": language_code,
            "maxAgeDays": max_age_days
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params, timeout=10) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        return {"error": f"API error: {response.status}", "status": response.status}
        except Exception as e:
            return {"error": str(e)}
    
    def parse_results(self, response):
        if not response or "claims" not in response:
            return []
        
        results = []
        for claim in response.get("claims", []):
            claim_review = claim.get("claimReview", [{}])[0] if claim.get("claimReview") else {}
            
            result = {
                "text": claim.get("text", ""),
                "claimant": claim.get("claimant", ""),
                "claim_date": claim.get("claimDate", ""),
                "rating": claim_review.get("textualRating", "Unknown"),
                "url": claim_review.get("url", ""),
                "publisher": claim_review.get("publisher", {}).get("name", "Unknown")
            }
            results.append(result)
        
        return results

# Singleton instance
google_fact_check = GoogleFactCheckAPI()