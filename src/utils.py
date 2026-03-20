"""Utility functions for LinkedIn content automation"""
import logging
import json
from datetime import datetime
from typing import Any, Dict


def setup_logging(log_file: str = 'linkedin_poster.log', level=logging.INFO):
    """
    Setup logging configuration
    
    Args:
        log_file: Path to log file
        level: Logging level
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


def log_post_metadata(
    post_id: str,
    article_title: str,
    image_path: str,
    timestamp: datetime = None
) -> str:
    """
    Log post metadata for future reference
    
    Args:
        post_id: LinkedIn post ID
        article_title: Article title posted
        image_path: Path to image used
        timestamp: Timestamp of posting
        
    Returns:
        Path to metadata file
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    metadata = {
        'post_id': post_id,
        'article_title': article_title,
        'image_path': image_path,
        'timestamp': timestamp.isoformat(),
        'platform': 'LinkedIn'
    }
    
    filename = f"posts/metadata_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
    
    try:
        with open(filename, 'w') as f:
            json.dump(metadata, f, indent=2)
        return filename
    except Exception as e:
        logging.error(f"Error logging metadata: {str(e)}")
        return None


def validate_credentials(
    access_token: str,
    person_urn: str,
    api_key: str
) -> bool:
    """
    Validate that credentials are not empty
    
    Args:
        access_token: LinkedIn access token
        person_urn: LinkedIn Person URN
        api_key: News API key
        
    Returns:
        True if all credentials are present
    """
    credentials = {
        'access_token': access_token,
        'person_urn': person_urn,
        'api_key': api_key
    }
    
    missing = [key for key, value in credentials.items() if not value]
    
    if missing:
        raise ValueError(f"Missing credentials: {', '.join(missing)}")
    
    return True


def format_post_text(
    title: str,
    description: str = "",
    max_length: int = 500,
    hashtags: list = None
) -> str:
    """
    Format text for LinkedIn post with proper length and hashtags
    
    Args:
        title: Post title
        description: Post description
        max_length: Maximum character length
        hashtags: List of hashtags to add
        
    Returns:
        Formatted post text
    """
    if hashtags is None:
        hashtags = ['#AI', '#MachineLearning', '#Tech']
    
    hashtag_string = ' '.join(hashtags)
    
    # Combine title and description
    main_text = title
    if description:
        main_text += f"\n\n{description}"
    
    # Truncate if necessary
    if len(main_text) + len(hashtag_string) > max_length:
        main_text = main_text[:max_length - len(hashtag_string) - 3] + "..."
    
    # Add hashtags
    post_text = f"{main_text}\n\n{hashtag_string}"
    
    return post_text.strip()
