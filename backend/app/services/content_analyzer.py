import re
import asyncio
from textblob import TextBlob
from app.utils.helpers import check_sensational_language, analyze_sentiment
from app.utils.constants import SENSATIONAL_KEYWORDS

class ContentAnalyzer:
    def __init__(self):
        self.sensational_keywords = SENSATIONAL_KEYWORDS
    
    async def analyze_content_quality(self, text):
        """Analyze various aspects of content quality"""
        # Basic statistics
        word_count = len(text.split())
        char_count = len(text)
        sentence_count = len(re.findall(r'[.!?]+', text))
        
        # Sentiment analysis
        sentiment = await analyze_sentiment(text)
        
        # Sensational language detection
        sensational_score = await check_sensational_language(text)
        
        # Readability score (simplified)
        readability = await self.calculate_readability(text)
        
        # Clickbait detection
        clickbait_score = await self.detect_clickbait(text)
        
        return {
            "word_count": word_count,
            "char_count": char_count,
            "sentence_count": sentence_count,
            "sentiment": sentiment,
            "sensational_score": sensational_score,
            "readability": readability,
            "clickbait_score": clickbait_score,
            "quality_score": await self.calculate_quality_score(
                word_count, sensational_score, readability, clickbait_score
            )
        }
    
    async def calculate_readability(self, text):
        """Calculate a simplified readability score"""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        
        if not sentences or not words:
            return 0.5
        
        avg_sentence_length = len(words) / len(sentences)
        
        # Normalize to 0-1 scale (lower is better for readability)
        readability = min(1, max(0, (avg_sentence_length - 5) / 20))
        return 1 - readability  # Invert so higher is better
    
    async def detect_clickbait(self, text):
        """Detect clickbait patterns in text"""
        lines = text.split('\n')
        headline = lines[0] if lines else ""
        
        clickbait_indicators = 0
        
        # Check for sensational words in headline
        headline_lower = headline.lower()
        for keyword in self.sensational_keywords:
            if keyword in headline_lower:
                clickbait_indicators += 1
        
        # Check for excessive punctuation
        if headline.count('!') > 2 or headline.count('?') > 2:
            clickbait_indicators += 1
        
        # Check for ALL CAPS words
        if re.search(r'\b[A-Z]{3,}\b', headline):
            clickbait_indicators += 1
        
        # Normalize score
        return min(1, clickbait_indicators / 5)
    
    async def calculate_quality_score(self, word_count, sensational_score, readability, clickbait_score):
        """Calculate overall content quality score"""
        # Weighted average of various factors
        weights = {
            "word_count": 0.2,  # Longer content is generally better
            "sensational": 0.3,  # Negative impact of sensational language
            "readability": 0.3,  # Positive impact of good readability
            "clickbait": 0.2,   # Negative impact of clickbait
        }
        
        # Normalize word count (500-2000 words is ideal)
        word_count_score = min(1, max(0, (word_count - 100) / 1000))
        
        # Calculate weighted score
        score = (
            weights["word_count"] * word_count_score +
            weights["readability"] * readability -
            weights["sensational"] * (sensational_score / 5) -
            weights["clickbait"] * clickbait_score
        )
        
        return max(0, min(1, score))