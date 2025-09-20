from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import logging
from decouple import config
import re
import asyncio
from typing import List, Dict, Any

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Google Fact Check API Detector", 
    version="4.1",
    description="Pure Google Fact Check API integration for real-time news verification"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Google Fact Check API
GOOGLE_API_KEY = config("GOOGLE_FACT_CHECK_API_KEY", default="")

if GOOGLE_API_KEY:
    try:
        fact_check_service = build('factchecktools', 'v1alpha1', developerKey=GOOGLE_API_KEY)
        logger.info("Google Fact Check API initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Google Fact Check API: {e}")
        fact_check_service = None
else:
    logger.error("Google Fact Check API key not found. Please add GOOGLE_FACT_CHECK_API_KEY to your .env file")
    fact_check_service = None

class NewsItem(BaseModel):
    text: str
    url: str = None

class FactCheckResult(BaseModel):
    prediction: str
    confidence: float
    source: str
    text_preview: str
    detailed_analysis: Dict[str, Any]

def extract_claims_from_text(text: str) -> List[str]:
    """
    Extract potential factual claims from text for Google API checking
    """
    # Remove very short texts and non-claims
    if len(text.strip()) < 10:
        return []
    
    # For short texts, use the whole text as a claim
    if len(text.split()) <= 10:
        return [text]
    
    # Split into sentences and filter for potential claims
    sentences = re.split(r'[.!?]', text)
    potential_claims = []
    
    for sentence in sentences:
        sentence = sentence.strip()
        if (len(sentence) > 10 and  # Reasonable length
            not sentence.startswith(('I think', 'I believe', 'In my opinion', 'Maybe', 'Perhaps')) and
            not '?' in sentence and  # Not questions
            not sentence.isupper() and  # Not shouting
            has_factual_indicators(sentence)):
            potential_claims.append(sentence)
    
    return potential_claims[:3]  # Limit to 3 claims

def has_factual_indicators(sentence: str) -> bool:
    """Check if sentence contains indicators of factual claims"""
    factual_indicators = [
        'is', 'are', 'was', 'were', 'has been', 'have been', 'will be',
        'study shows', 'research found', 'according to', 'report says',
        'data shows', 'experts say', 'scientists found', 'confirmed',
        'announced', 'revealed', 'discovered', 'proved', 'evidence shows',
        'causes', 'results in', 'leads to', 'means that', 'vaccines',
        'covid', 'coronavirus', '5g', 'microchip', 'died', 'death'
    ]
    
    sentence_lower = sentence.lower()
    return any(indicator in sentence_lower for indicator in factual_indicators)

async def check_google_fact_check(query: str) -> Dict[str, Any]:
    """Check claims using Google Fact Check API"""
    if not GOOGLE_API_KEY or not fact_check_service:
        return {"available": False, "error": "API not configured"}
    
    try:
        request = fact_check_service.claims().search(
            query=query[:120],  # Limit query length
            languageCode="en",
            maxAgeDays=730,  # 2 years limit
            reviewPublisherSiteFilter=""
        )
        response = request.execute()
        return parse_google_response(response)
    except HttpError as e:
        logger.error(f"Google Fact Check API error: {e}")
        return {"available": False, "error": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"available": False, "error": str(e)}

def parse_google_response(response: Dict) -> Dict[str, Any]:
    """Parse Google Fact Check API response with detailed analysis"""
    if not response or "claims" not in response or not response["claims"]:
        return {"available": False, "results": [], "total_matches": 0}
    
    results = []
    for claim in response.get("claims", []):
        claim_reviews = claim.get("claimReview", [])
        if not claim_reviews:
            continue
            
        for review in claim_reviews[:2]:  # Limit to 2 reviews per claim
            result = {
                "claim": claim.get("text", ""),
                "claimant": claim.get("claimant", ""),
                "claim_date": claim.get("claimDate", ""),
                "rating": review.get("textualRating", "Unknown").lower(),
                "rating_url": review.get("url", ""),
                "publisher": review.get("publisher", {}).get("name", "Unknown"),
                "review_date": review.get("reviewDate", ""),
                "title": review.get("title", ""),
                "language": review.get("languageCode", "en")
            }
            results.append(result)
    
    return {
        "available": True, 
        "results": results, 
        "total_matches": len(results)
    }

def analyze_ratings(fact_check_results: List[Dict]) -> Dict[str, Any]:
    """Analyze fact check ratings to determine truthfulness"""
    if not fact_check_results:
        return {"prediction": "Uncertain", "confidence": 0.5, "details": [], "total_checks": 0}
    
    ratings = []
    rating_details = []
    publisher_weights = []
    
    for result in fact_check_results:
        rating = result["rating"]
        publisher = result["publisher"].lower()
        
        # Weight publishers by credibility
        publisher_weight = 1.0
        if any(credible in publisher for credible in ["reuters", "associated press", "ap", "bbc", "factcheck.org", "snopes", "poynter"]):
            publisher_weight = 1.5
        elif any(questionable in publisher for questionable in ["blog", "opinion", "unknown"]):
            publisher_weight = 0.7
        
        # Convert ratings to numerical scores
        if any(false_word in rating for false_word in ["false", "incorrect", "misleading", "fabricated", "unfounded", "baseless", "debunked"]):
            score = 0.0  # Fake
            confidence = 0.95
        elif any(true_word in rating for true_word in ["true", "correct", "accurate", "verified", "factual", "confirmed"]):
            score = 1.0  # True
            confidence = 0.92
        elif any(mixed_word in rating for mixed_word in ["mixture", "partially", "half", "mostly", "outdated"]):
            score = 0.5  # Mixed
            confidence = 0.7
        else:
            score = 0.5  # Uncertain
            confidence = 0.5
        
        ratings.append(score * publisher_weight)
        publisher_weights.append(publisher_weight)
        rating_details.append({
            "claim": result["claim"],
            "rating": rating,
            "publisher": result["publisher"],
            "score": score,
            "confidence": confidence,
            "url": result["rating_url"]
        })
    
    if not ratings:
        return {"prediction": "Uncertain", "confidence": 0.5, "details": [], "total_checks": 0}
    
    # Calculate weighted average
    weighted_avg = sum(ratings) / sum(publisher_weights)
    avg_confidence = sum([detail["confidence"] * weight for detail, weight in zip(rating_details, publisher_weights)]) / sum(publisher_weights)
    
    # Determine final prediction with HIGHER confidence
    if weighted_avg < 0.3:
        prediction = "Fake"
        confidence = min(0.98, avg_confidence + (1 - weighted_avg) * 0.3)
    elif weighted_avg > 0.7:
        prediction = "Real"
        confidence = min(0.98, avg_confidence + weighted_avg * 0.3)
    else:
        prediction = "Uncertain"
        confidence = max(0.6, avg_confidence)  # Higher minimum confidence
    
    return {
        "prediction": prediction,
        "confidence": confidence,
        "weighted_average": weighted_avg,
        "details": rating_details,
        "total_checks": len(ratings)
    }

@app.get("/")
def read_root():
    return {
        "message": "Pure Google Fact Check API News Verifier", 
        "status": "active",
        "version": "4.1",
        "api_configured": bool(GOOGLE_API_KEY),
        "features": ["Google Fact Check API Only", "Real-time Verification", "Publisher Credibility Weighting"]
    }

@app.post("/predict", response_model=FactCheckResult)
async def predict_news(news: NewsItem):
    """
    Analyze news content using ONLY Google Fact Check API
    No ML model - pure API-based fact checking
    """
    if not GOOGLE_API_KEY or not fact_check_service:
        raise HTTPException(status_code=500, detail="Google Fact Check API not configured")
    
    try:
        logger.info(f"Analyzing text: {news.text[:100]}...")
        
        # Extract potential claims from the text
        claims = extract_claims_from_text(news.text)
        logger.info(f"Extracted {len(claims)} potential claims for fact checking")
        
        # If no claims extracted, use the whole text
        if not claims:
            claims = [news.text]
            logger.info(f"Using full text as claim: {news.text[:50]}...")
        
        # Check each claim with Google Fact Check API
        all_results = []
        for claim in claims:
            logger.info(f"Checking claim: {claim[:50]}...")
            result = await check_google_fact_check(claim)
            if result["available"] and result["results"]:
                all_results.extend(result["results"])
            # Add delay to avoid rate limiting
            await asyncio.sleep(0.3)
        
        logger.info(f"Total fact check results found: {len(all_results)}")
        
        # Analyze the ratings to determine overall truthfulness
        analysis = analyze_ratings(all_results)
        
        # Prepare response
        result = {
            "prediction": analysis["prediction"],
            "confidence": analysis["confidence"],
            "source": "Google Fact Check API",
            "text_preview": news.text[:200] + "..." if len(news.text) > 200 else news.text,
            "detailed_analysis": {
                "total_claims_checked": len(claims),
                "total_fact_checks_found": analysis["total_checks"],
                "weighted_truth_score": analysis["weighted_average"],
                "fact_check_details": analysis["details"],
                "notes": [
                    "Analysis based solely on Google Fact Check API",
                    f"Checked {len(claims)} potential claims in the text",
                    f"Found {analysis['total_checks']} relevant fact checks",
                    "Publisher credibility weighting applied to scores"
                ]
            }
        }
        
        logger.info(f"Final prediction: {result['prediction']} with confidence {result['confidence']}")
        return result
        
    except Exception as e:
        logger.error(f"Error in prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health_check():
    return {
        "status": "healthy" if GOOGLE_API_KEY else "unhealthy",
        "service": "Google Fact Check API",
        "api_configured": bool(GOOGLE_API_KEY),
        "message": "Ready for real-time fact checking" if GOOGLE_API_KEY else "API key missing"
    }

@app.get("/test-api")
async def test_api():
    """Test endpoint to verify Google API is working"""
    if not GOOGLE_API_KEY:
        return {"status": "error", "message": "API key not configured"}
    
    # Test with a known fact-checked claim
    test_claim = "COVID-19 vaccines contain microchips"
    result = await check_google_fact_check(test_claim)
    
    return {
        "test_claim": test_claim,
        "api_working": result["available"],
        "results_found": len(result["results"]) if result["available"] else 0,
        "details": result if result["available"] else "No results or API error"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)