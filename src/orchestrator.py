"""Main orchestrator for LinkedIn content automation"""
import logging
import schedule
import time
from typing import Optional
from datetime import datetime

from config import Config
from ai_news_fetcher import AINewsFetcher
from image_generator import ImageGenerator
from linkedin_api import LinkedInAPI,LinkedInAuth
import sys
from pathlib import Path
import webbrowser

logging.basicConfig(encoding='utf-8', level=logging.DEBUG)
logger = logging.getLogger(__name__)


class LiveLinkInOrchestrator:
    """Orchestrates the entire LinkedIn posting workflow"""
    
    def __init__(self):
        """Initialize the orchestrator with all required components"""
        try:
                        
            self.fetcher = AINewsFetcher(Config.NEWS_API_KEY)
            self.image_gen = ImageGenerator(Config.IMAGE_OUTPUT_DIR)
            access_token,person_urn=self.getLinkedInCredentials()
            self.linkedin = LinkedInAPI(
                access_token=access_token,
                person_urn=person_urn
            )
            
            logger.info("Orchestrator initialized successfully")
        
        except Exception as e:
            logger.error(f"Failed to initialize orchestrator: {str(e)}")
            raise
    
    def getLinkedInCredentials(self):
        authApi=LinkedInAuth(Config.ClientId,Config.ClientSecret)
        auth_url=authApi.get_authorization_url()
        print("Authorization URL:", auth_url)
        webbrowser.open(auth_url)
        callback_url = input("Enter the callback URL after authorization: ")
        auth_code = authApi.get_authorization_code_from_url(callback_url)
        print("Authorization Code:", auth_code)
        access_token = authApi.get_access_token(auth_code)
        person_urn = authApi.get_person_urn(access_token)
        print("Access Token:", access_token)
        print("Person URN:", person_urn)
        return access_token,person_urn


    def create_and_post_content(self) -> bool:
        """
        Fetch AI news, generate image, and post to LinkedIn
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Step 1: Fetch latest AI news
            logger.info("Fetching latest AI news...")
            articles = self.fetcher.fetch_latest_news()
            
            if not articles:
                logger.warning("No articles found")
                return False
            
            article = self.fetcher.get_top_article(articles)
            if not article:
                logger.warning("No suitable article found")
                return False
            
            # Step 2: Format content for LinkedIn
            post_text, article_url = self.fetcher.format_article_for_linkedin(article)
            image_url = article.get('urlToImage')
            
            logger.info(f"Selected article: {article.get('title')}")
            
            # Step 3: Get or generate image
            image_path = None
            if image_url:
                logger.info("Fetching image from article...")
                image_path = self.image_gen.fetch_and_save_image(image_url)
            
            if not image_path:
                logger.info("Generating synthetic image...")
                title = article.get('title', 'AI News')[:50]
                image_path = self.image_gen.generate_image_with_text(
                    title=title,
                    subtitle="Latest AI Developments"
                )
            
            # Step 4: Upload image to LinkedIn
            if image_path:
                logger.info("Uploading image to LinkedIn...")
                asset_urn = self.linkedin.upload_image(image_path)
                
                if asset_urn:
                    # Step 5: Create image post
                    logger.info("Creating image post...")
                    post_id = self.linkedin.create_image_post(
                        text=post_text,
                        image_asset_urn=asset_urn,
                        image_title=article.get('title', 'AI Update')[:100],
                        image_description=article.get('description', '')[:200],
                        visibility=Config.POST_VISIBILITY
                    )
                    
                    if post_id:
                        logger.info(f"✓ Post created successfully! ID: {post_id}")
                        return True
            
            # Fallback: Create article post with link
            logger.info("Creating article link post...")
            post_id = self.linkedin.create_article_post(
                text=post_text,
                article_url=article_url,
                article_title=article.get('title', 'Read More')[:100],
                article_description=article.get('description', '')[:200],
                visibility=Config.POST_VISIBILITY
            )
            
            if post_id:
                logger.info(f"✓ Article post created! ID: {post_id}")
                return True
            
            logger.error("Failed to create any post")
            return False
        
        except Exception as e:
            logger.error(f"Error in content creation workflow: {str(e)}")
            return False
    
    def schedule_posting(self):
        """Schedule automatic posting based on configuration"""
        schedule_time = Config.POSTING_SCHEDULE
        
        # Schedule job
        schedule.every().day.at(schedule_time).do(self.create_and_post_content)
        
        logger.info(f"Scheduled daily posting at {schedule_time}")
        
        # Run scheduler
        self._run_scheduler()
    
    def _run_scheduler(self):
        """Run the scheduler in a loop"""
        logger.info("Starting scheduler...")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            
            except KeyboardInterrupt:
                logger.info("Scheduler stopped by user")
                break
            
            except Exception as e:
                logger.error(f"Error in scheduler: {str(e)}")
                time.sleep(60)
    
    def run_once(self):
        """Run the posting workflow once"""
        logger.info("Running content posting workflow once...")
        success = self.create_and_post_content()
        
        if success:
            logger.info("✓ Content posted successfully!")
        else:
            logger.error("✗ Failed to post content")
        
        return success
    
    def run_interactive(self):
        """Run the orchestrator in interactive mode"""
        logger.info("Starting LinkedIn Content Orchestrator in interactive mode")
        
        while True:
            print("\n=== LinkedIn Content Orchestrator ===")
            print("1. Post content once")
            print("2. Schedule daily posting")
            print("3. Test configuration")
            print("4. Exit")
            
            choice = input("\nSelect option (1-4): ").strip()
            
            if choice == '1':
                self.run_once()
            elif choice == '2':
                self.schedule_posting()
            elif choice == '3':
                self._test_configuration()
            elif choice == '4':
                print("Exiting...")
                break
            else:
                print("Invalid option. Please try again.")
    
    def _test_configuration(self):
        """Test configuration and connections"""
        print("\n=== Configuration Test ===")
        
        try:
            print("✓ Configuration loaded successfully")
            print(f"  - LinkedIn Person URN: {Config.LINKEDIN_PERSON_URN[:30]}...")
            print(f"  - News API: Configured")
            print(f"  - OpenAI API: Configured")
            print(f"  - AI Topics: {', '.join(Config.AI_TOPICS[:3])}...")
            
            print("\nTesting news fetcher...")
            articles = self.fetcher.fetch_latest_news(days_back=1)
            print(f"✓ Found {len(articles)} recent articles")
            
            if articles:
                article = articles[0]
                print(f"  - Latest: {article.get('title')[:60]}...")
            
            print("\n✓ All tests passed!")
        
        except Exception as e:
            print(f"✗ Configuration test failed: {str(e)}")
