# List of credible news sources
CREDIBLE_SOURCES = [
    "reuters.com", "apnews.com", "bbc.com", "npr.org", "theguardian.com",
    "nytimes.com", "washingtonpost.com", "wsj.com", "bloomberg.com",
    "economist.com", "pbs.org", "propublica.org", "abcnews.go.com",
    "cbsnews.com", "nbcnews.com", "cnn.com", "usatoday.com", "time.com",
    "newsweek.com", "latimes.com", "chicagotribune.com"
]

# Known fake news domains
FAKE_NEWS_SOURCES = [
    "infowars.com", "naturalnews.com", "beforeitsnews.com",
    "worldnewsdailyreport.com", "theonion.com"  # Satire
]

# Fact-checking API endpoints (you'll need to get API keys)
FACT_CHECK_APIS = {
    "google_fact_check": "https://factchecktools.googleapis.com/v1alpha1/claims:search",
    "media_bias_fact_check": "https://media-bias-fact-check.googleapis.com/search"
}

# Keywords that often appear in fake news
SENSATIONAL_KEYWORDS = [
    "shocking", "astounding", "you won't believe", "doctors hate", 
    "miracle cure", "secret", "they don't want you to know",
    "conspiracy", "cover-up", "mainstream media won't tell you"
]