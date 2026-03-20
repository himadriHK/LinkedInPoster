"""Configuration management for LinkedIn Poster"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class"""
    
    # LinkedIn API Configuration
    LINKEDIN_ACCESS_TOKEN = os.getenv('LINKEDIN_ACCESS_TOKEN')
    LINKEDIN_PERSON_URN = os.getenv('LINKEDIN_PERSON_URN')
    ClientId="86hm2hvuq3urld"
    ClientSecret="WPL_AP1.M1VQY8Z3H8dm1MfJ.rddcdw=="
    
    # News API Configuration
    NEWS_API_KEY = '49bdb0a976df4c3797400ad92f1d4cdf'
    NEWS_API_ENDPOINT = "https://newsapi.org/v2/everything"
    
    # OpenAI Configuration (for image generation)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo')
    
    # Image Configuration
    IMAGE_WIDTH = int(os.getenv('IMAGE_WIDTH', '800'))
    IMAGE_HEIGHT = int(os.getenv('IMAGE_HEIGHT', '600'))
    IMAGE_OUTPUT_DIR = os.getenv('IMAGE_OUTPUT_DIR', 'generated_images/')
    
    # LinkedIn Post Configuration
    POST_VISIBILITY = os.getenv('POST_VISIBILITY', 'PUBLIC')
    AI_TOPICS = os.getenv('AI_TOPICS', 'AI,machine learning,neural networks,large language models,deep learning').split(',')
    
    # Scheduling Configuration
    POSTING_SCHEDULE = os.getenv('POSTING_SCHEDULE', '09:00')  # 24-hour format
    DAILY_POSTS = int(os.getenv('DAILY_POSTS', '1'))
    
    # Rate Limiting
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '30'))
    RETRY_ATTEMPTS = int(os.getenv('RETRY_ATTEMPTS', '3'))
    
