"""Fetches latest AI-related news from various sources"""
import requests
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from config import Config

logger = logging.getLogger(__name__)


class AINewsFetcher:
    """Fetches latest AI and machine learning news"""
    
    def __init__(self, api_key: str):
        """
        Initialize the News Fetcher
        
        Args:
            api_key: NewsAPI API key
        """
        self.api_key = api_key
        self.base_url = Config.NEWS_API_ENDPOINT
        self.timeout = Config.REQUEST_TIMEOUT
        self.retry_attempts = Config.RETRY_ATTEMPTS
    
    def fetch_latest_news(
        self,
        topics: Optional[List[str]] = None,
        days_back: int = 1,
        language: str = 'en',
        country: Optional[str] = None
    ) -> List[Dict]:
        """
        Fetch latest AI-related news
        
        Args:
            topics: List of search topics (default from config)
            days_back: Number of days to search back
            language: Language code (e.g., 'en')
            country: Country code (optional)
            
        Returns:
            List of news articles
        """
        if topics is None:
            topics = Config.AI_TOPICS
        
        all_articles = []
        
        for topic in topics:
            try:
                articles = self._fetch_topic_news(
                    topic=topic,
                    days_back=days_back,
                    language=language
                )
                all_articles.extend(articles)
                logger.info(f"Fetched {len(articles)} articles for topic: {topic}")
            except Exception as e:
                logger.error(f"Error fetching news for topic {topic}: {str(e)}")
                continue
        
        # Sort by published date (most recent first)
        all_articles.sort(
            key=lambda x: x.get('publishedAt', ''),
            reverse=True
        )
        
        return all_articles
    
    def _fetch_topic_news(
        self,
        topic: str,
        days_back: int = 2,
        language: str = 'en'
    ) -> List[Dict]:
        """
        Fetch news for a specific topic
        
        Args:
            topic: Search topic
            days_back: Number of days to search back
            language: Language code
            
        Returns:
            List of articles
        """
        from_date = (datetime.today() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        params = {
            'q': topic,
            'apiKey': self.api_key,
            'language': language,
            'from': from_date,
            'sortBy': 'relevance',
            'pageSize': 50,
            'searchIn': 'title'
        }
        
        try:
            response = requests.get(
                self.base_url,
                params=params,
                timeout=self.timeout,
                verify=False  # Disable SSL verification for testing (not recommended for production)
            )
            response.raise_for_status()
            
            data = response.json()
            articles = data.get('articles', [])
            
            # Filter out articles without images
            articles_with_images = [
                article for article in articles
                if article.get('urlToImage')
            ]
            
            return articles_with_images
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error while fetching news: {str(e)}")
            raise
    
    def get_top_article(self, articles: List[Dict]) -> Optional[Dict]:
        """
        Get the most relevant article from a list
        
        Args:
            articles: List of articles
            
        Returns:
            Top article or None
        """
        if not articles:
            return None
        
        return articles[0]
    
    def format_article_for_linkedin(self, article: Dict) -> tuple[str, str]:
        """
        Format an article for LinkedIn posting
        
        Args:
            article: Article dictionary
            
        Returns:
            Tuple of (post_text, article_url)
        """
        title = article.get('title', 'AI News')
        description = article.get('description', '')
        source = article.get('source', {}).get('name', 'News Source')
        url = article.get('url', '')
        
        # Create engaging post content
        post_text = f"""📰 Latest in AI: {title}

{description[:300]}...

#AI #MachineLearning #ArtificialIntelligence #Tech #Innovation
"""
        
        return post_text.strip(), url
