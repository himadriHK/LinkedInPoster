#!/usr/bin/env python3
"""
Setup wizard for LinkedIn Content Automation
Guides user through initial configuration
"""
import os
import sys
from pathlib import Path


def print_header():
    """Print welcome header"""
    print("\n" + "="*60)
    print("LinkedIn Content Automation - Setup Wizard")
    print("="*60 + "\n")


def get_linkedin_credentials():
    """Get LinkedIn credentials from user"""
    print("📱 LinkedIn API Credentials")
    print("-" * 40)
    
    access_token = input("Enter your LinkedIn Access Token: ").strip()
    if not access_token:
        print("❌ Access token is required!")
        return None
    
    person_urn = input("Enter your Person URN (urn:li:person:xxxxx): ").strip()
    if not person_urn or not person_urn.startswith("urn:li:person:"):
        print("❌ Invalid Person URN format!")
        return None
    
    return {
        'LINKEDIN_ACCESS_TOKEN': access_token,
        'LINKEDIN_PERSON_URN': person_urn
    }


def get_api_keys():
    """Get API keys from user"""
    print("\n🔑 API Keys")
    print("-" * 40)
    
    api_config = {}
    
    news_api = input("Enter your NewsAPI key: ").strip()
    if not news_api:
        print("❌ NewsAPI key is required!")
        return None
    api_config['NEWS_API_KEY'] = news_api
    
    openai_key = input("Enter your OpenAI API key (optional, press Enter to skip): ").strip()
    if openai_key:
        api_config['OPENAI_API_KEY'] = openai_key
    else:
        api_config['OPENAI_API_KEY'] = ""
    
    return api_config


def get_posting_preferences():
    """Get user preferences for posting"""
    print("\n⚙️  Posting Preferences")
    print("-" * 40)
    
    prefs = {}
    
    schedule = input("Daily posting time (24-hour format, e.g., 09:00): ").strip()
    if not schedule:
        schedule = "09:00"
    prefs['POSTING_SCHEDULE'] = schedule
    
    visibility = input("Post visibility [PUBLIC/CONNECTIONS] (default: PUBLIC): ").strip().upper()
    if visibility not in ['PUBLIC', 'CONNECTIONS']:
        visibility = 'PUBLIC'
    prefs['POST_VISIBILITY'] = visibility
    
    topics = input("AI topics to follow (comma-separated, or press Enter for defaults): ").strip()
    if not topics:
        topics = "AI,machine learning,neural networks,large language models,deep learning"
    prefs['AI_TOPICS'] = topics
    
    return prefs


def create_env_file(config):
    """Create .env file with configuration"""
    env_path = Path('.env')
    
    content = """# LinkedIn Content Automation - Configuration File
# This file contains sensitive credentials - DO NOT COMMIT TO GIT

# LinkedIn API Credentials
LINKEDIN_ACCESS_TOKEN={access_token}
LINKEDIN_PERSON_URN={person_urn}

# News API Configuration
NEWS_API_KEY={news_api_key}

# OpenAI Configuration (optional)
OPENAI_API_KEY={openai_key}
OPENAI_MODEL=gpt-4-turbo

# Image Configuration
IMAGE_WIDTH=1200
IMAGE_HEIGHT=630
IMAGE_OUTPUT_DIR=generated_images/

# LinkedIn Post Configuration
POST_VISIBILITY={visibility}
AI_TOPICS={ai_topics}

# Scheduling Configuration
POSTING_SCHEDULE={schedule}
DAILY_POSTS=1

# Rate Limiting
REQUEST_TIMEOUT=30
RETRY_ATTEMPTS=3
""".format(**config)
    
    try:
        env_path.write_text(content)
        print(f"\n✅ Configuration saved to {env_path}")
        return True
    except Exception as e:
        print(f"\n❌ Error saving configuration: {str(e)}")
        return False


def test_configuration():
    """Test if credentials work"""
    print("\n🧪 Testing Configuration...")
    print("-" * 40)
    
    try:
        sys.path.insert(0, 'src')
        from config import Config
        from ai_news_fetcher import AINewsFetcher
        
        Config.validate()
        print("✅ Configuration validated")
        
        fetcher = AINewsFetcher(Config.NEWS_API_KEY)
        articles = fetcher.fetch_latest_news(days_back=1)
        print(f"✅ NewsAPI connection successful ({len(articles)} articles found)")
        
        return True
    
    except Exception as e:
        print(f"⚠️  Configuration test warning: {str(e)}")
        print("   You can still proceed, but verify credentials are correct")
        return False


def main():
    """Main setup wizard"""
    print_header()
    
    print("This wizard will help you configure the LinkedIn Content Automation system.")
    print("You'll need:")
    print("  • LinkedIn API credentials (from https://www.linkedin.com/developers)")
    print("  • NewsAPI key (from https://newsapi.org)")
    print("  • Your LinkedIn Person URN\n")
    
    # Gather configuration
    config = {}
    
    # LinkedIn credentials
    linkedin_config = get_linkedin_credentials()
    if not linkedin_config:
        print("\n❌ Setup cancelled - LinkedIn credentials required")
        sys.exit(1)
    config.update(linkedin_config)
    
    # API keys
    api_config = get_api_keys()
    if not api_config:
        print("\n❌ Setup cancelled - NewsAPI key required")
        sys.exit(1)
    config.update(api_config)
    
    # Preferences
    prefs = get_posting_preferences()
    config.update(prefs)
    
    # Create .env file
    print("\n💾 Saving configuration...")
    if not create_env_file(config):
        sys.exit(1)
    
    # Optional testing
    print("\n" + "="*60)
    test_now = input("Test configuration now? [y/N]: ").strip().lower()
    
    if test_now == 'y':
        test_configuration()
    
    # Completion
    print("\n" + "="*60)
    print("✅ Setup Complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Run: python main.py --mode interactive")
    print("2. Select option 1 to post content immediately")
    print("3. Or select option 2 to schedule daily posting")
    print("\nFor more information, see README.md")
    print()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup error: {str(e)}")
        sys.exit(1)
