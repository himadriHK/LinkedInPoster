import sys
import os
from pathlib import Path
import urllib3

urllib3.disable_warnings()

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
from ai_news_fetcher import AINewsFetcher
api=AINewsFetcher("49bdb0a976df4c3797400ad92f1d4cdf")
articles=api.fetch_latest_news(days_back=1)
print(f"Articles found: {len(articles)}")
print("Sample article:")
if articles:
    article = articles[1]
    print(f"Title: {article.get('title')}")
    print(f"Source: {article.get('source', {}).get('name')}")
    print(f"Published At: {article.get('publishedAt')}")
    print(f"URL: {article.get('url')}")
    print(f"Description: {article.get('description')}")
    print(f"Image URL: {article.get('urlToImage')}")