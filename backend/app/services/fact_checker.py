import aiohttp
import asyncio
from decouple import config
from app.utils.helpers import make_async_request

class FactChecker:
    def __init__(self):
        self.google_api_key = config("GOOGLE_FACT_CHECK_API_KEY", default="")
    
    async def check_google_fact_check(self, query):
        """Check claims using Google Fact Check API"""
        if not self.google_api_key:
            return {"available": False, "error": "API key not configured"}
        
        url = f"https://factchecktools.googleapis.com/v1alpha1/claims:search"
        params = {
            "key": self.google_api_key,
            "query": query[:100],  # Limit query length
            "languageCode": "en"
        }
        
        try:
            response = await make_async_request(url, params=params)
            return self.parse_google_response(response)
        except Exception as e:
            return {"available": False, "error": str(e)}
    
    def parse_google_response(self, response):
        """Parse Google Fact Check API response"""
        if not response or "claims" not in response:
            return {"available": False, "results": []}
        
        results = []
        for claim in response.get("claims", [])[:3]:  # Limit to top 3 results
            result = {
                "claim": claim.get("text", ""),
                "claimant": claim.get("claimant", ""),
                "claim_date": claim.get("claimDate", ""),
                "rating": self.extract_rating(claim),
                "url": claim.get("claimReview", [{}])[0].get("url", "") if claim.get("claimReview") else ""
            }
            results.append(result)
        
        return {"available": True, "results": results}
    
    def extract_rating(self, claim):
        """Extract rating from claim review"""
        if not claim.get("claimReview"):
            return "Unknown"
        
        review = claim["claimReview"][0]
        return review.get("textualRating", "Unknown")
    
    async def check_claims(self, text):
        """Check factual claims in text"""
        # Extract potential claims (simple implementation)
        sentences = text.split('.')
        claims = [s.strip() for s in sentences if len(s.split()) > 5][:3]  # Top 3 sentences
        
        results = []
        for claim in claims:
            fact_check = await self.check_google_fact_check(claim)
            if fact_check["available"] and fact_check["results"]:
                results.append({
                    "claim": claim,
                    "fact_check": fact_check
                })
        
        return results