# LinkedIn Content Automation

Automatically create and post AI-related content to LinkedIn with images using NewsAPI and LinkedIn's Share on LinkedIn API.

## Features

✨ **Key Capabilities:**
- 📰 **AI News Fetching**: Automatically fetches latest AI and machine learning news using NewsAPI
- 🖼️ **Smart Image Handling**: 
  - Fetches images from articles
  - Generates branded AI-related images with text overlays
- 📱 **LinkedIn Integration**: Posts directly to LinkedIn with:
  - Text-only posts
  - Image posts with captions
  - Article link posts
- ⏰ **Scheduled Posting**: Automatically post at specific times daily
- 🔄 **Retry Logic**: Built-in retry mechanism for API failures
- 📊 **Logging**: Comprehensive logging of all operations
- ✅ **Interactive Mode**: User-friendly CLI interface

## Project Structure

```
LinkedInPoster/
├── src/
│   ├── __init__.py                   # Package initialization
│   ├── config.py                     # Configuration management
│   ├── ai_news_fetcher.py           # News fetching module
│   ├── image_generator.py           # Image generation/fetching
│   ├── linkedin_api.py              # LinkedIn API & OAuth wrapper
│   ├── linkedin_auth_setup.py       # Credential setup helper
│   ├── orchestrator.py              # Main workflow orchestrator
│   └── utils.py                     # Utility functions
├── tests/
│   ├── __init__.py
│   ├── test_linkedin_api.py         # LinkedIn API unit tests
│   └── test_linkedin_auth.py        # OAuth authentication tests
├── config/
│   └── example.env                  # Example configuration
├── setup_credentials.py              # Credential setup CLI script
├── setup.py                          # Interactive setup wizard
├── main.py                           # Entry point
├── requirements.txt                  # Python dependencies
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.8+
- LinkedIn Developer Account with "Share on LinkedIn" product enabled
- NewsAPI account and API key
- OpenAI API key (optional, for future image generation features)

### Getting LinkedIn Credentials (Automated)

The easiest way is to use the built-in OAuth 2.0 setup:

1. **Register as LinkedIn Developer**:
   - Go to https://www.linkedin.com/developers/apps
   - Create a new app

2. **Get Your Credentials**:
   - Copy your **Client ID** and **Client Secret**
   - Set Authorized redirect URL to: `http://localhost:8000/callback`

3. **Enable Share on LinkedIn Product**:
   - Navigate to "Products" tab
   - Add "Share on LinkedIn" (grants `w_member_social` scope)

4. **Run the automated setup**:
   ```bash
   python setup_credentials.py <client_id> <client_secret>
   ```

The script will:
   - Generate a LinkedIn authorization URL
   - Guide you through the OAuth 2.0 flow
   - Automatically retrieve your access token
   - Fetch your Person URN
   - Save everything to `.env`

### Getting LinkedIn Credentials (Manual)

If you prefer to manually get credentials:

1. **Get Access Token**:
   - Implement OAuth 2.0 authentication flow manually
   - Request the `w_member_social` scope
   - Save your access token

2. **Get Your Person URN**:
   - Use the `/me` endpoint with your access token
   - Example: `urn:li:person:8675309`

Or use the `LinkedInAuth` class directly in your code:
```python
from linkedin_api import LinkedInAuth

auth = LinkedInAuth(client_id, client_secret)
access_token, person_urn = auth.get_credentials(authorization_code)
```

### Getting API Keys

- **NewsAPI**: Register at https://newsapi.org and get your API key
- **OpenAI API**: Register at https://openai.com/api and get your API key

## Installation

1. **Clone or create the project**:
```bash
cd LinkedInPoster
```

2. **Create virtual environment** (recommended):
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Setup LinkedIn Credentials** (Automated):

The easiest way to get LinkedIn API credentials is to use the interactive setup script:

```bash
python setup_credentials.py <client_id> <client_secret>
```

Or, run it without arguments and it will prompt you:
```bash
python setup_credentials.py
```

This will:
- Generate an authorization URL
- Guide you through LinkedIn OAuth 2.0 flow
- Retrieve your access token and Person URN automatically
- Save credentials to `.env`

**Or, setup environment variables manually**:
```bash
# Copy the example configuration
cp config/example.env .env

# Edit .env with your actual credentials
# nano .env  # or use your favorite editor
```

### .env Configuration Template

```env
# LinkedIn API Credentials
LINKEDIN_ACCESS_TOKEN=your_access_token_here
LINKEDIN_PERSON_URN=urn:li:person:your_id_here

# API Keys
NEWS_API_KEY=your_newsapi_key_here
OPENAI_API_KEY=your_openai_key_here

# Image Settings
IMAGE_WIDTH=1200
IMAGE_HEIGHT=630
IMAGE_OUTPUT_DIR=generated_images/

# LinkedIn Post Settings
POST_VISIBILITY=PUBLIC
AI_TOPICS=AI,machine learning,neural networks,large language models

# Scheduling
POSTING_SCHEDULE=09:00
DAILY_POSTS=1

# Timeouts
REQUEST_TIMEOUT=30
RETRY_ATTEMPTS=3
```

## Usage

### Interactive Mode (Recommended for First Use)
```bash
python main.py --mode interactive
```

Menu options:
1. **Post content once** - Create and post content immediately
2. **Schedule daily posting** - Automatically post at configured time
3. **Test configuration** - Verify all credentials and connections
4. **Exit** - Close the application

### Command Line Modes

**Post once immediately**:
```bash
python main.py --mode once
```

**Schedule daily posting**:
```bash
python main.py --mode schedule
```

**Test configuration**:
```bash
python main.py --mode test --log-level DEBUG
```

### Options

- `--mode {once|schedule|interactive|test}` - Execution mode (default: interactive)
- `--log-level {DEBUG|INFO|WARNING|ERROR}` - Logging verbosity (default: INFO)

## How It Works

### Content Creation Workflow

```
1. Fetch AI News
   └─ Query NewsAPI for latest AI/ML articles
   
2. Select Top Article
   └─ Choose most relevant article with image
   
3. Generate/Fetch Image
   ├─ If article has image → Download and resize
   └─ Else → Generate branded image with title
   
4. Upload Image to LinkedIn
   └─ Register upload → Upload binary → Get asset URN
   
5. Create LinkedIn Post
   └─ Post with image, title, and engagement hashtags
```

### API Integration Details

#### LinkedIn API Workflow

**For Image Posts** (3 steps):

1. **Register Image Upload**:
```bash
POST https://api.linkedin.com/v2/assets?action=registerUpload
```

2. **Upload Image Binary**:
```bash
PUT <uploadUrl>
```

3. **Create Post with Asset**:
```bash
POST https://api.linkedin.com/v2/ugcPosts
```

**Rate Limits**:
- Member: 150 requests/day
- Application: 100,000 requests/day

## Module Documentation

### `ai_news_fetcher.py`
Handles fetching and formatting AI news.

**Key Classes**:
- `AINewsFetcher`: Main class for news fetching
  - `fetch_latest_news()`: Get articles for multiple topics
  - `format_article_for_linkedin()`: Convert article to post format

### `image_generator.py`
Manages image generation and fetching.

**Key Classes**:
- `ImageGenerator`: Image handling
  - `fetch_and_save_image()`: Download and save article images
  - `generate_image_with_text()`: Create branded images
  - `add_watermark()`: Add watermark to images

### `linkedin_api.py`
LinkedIn Share on LinkedIn API wrapper and OAuth 2.0 authentication.

**Key Classes**:
- `LinkedInAuth`: OAuth 2.0 authentication
  - `get_authorization_url()`: Generate user authorization URL
  - `get_access_token()`: Exchange authorization code for access token
  - `refresh_access_token()`: Refresh expired tokens
  - `get_person_urn()`: Fetch authenticated user's Person URN
  - `get_credentials()`: Complete OAuth flow to get token + URN

- `LinkedInAPI`: Share on LinkedIn API client
  - `upload_image()`: Upload image to LinkedIn
  - `create_text_post()`: Post text-only
  - `create_image_post()`: Post with image
  - `create_article_post()`: Post with article link

### `linkedin_auth_setup.py`
Helper module for credential setup and management.

**Key Classes**:
- `LinkedInAuthSetup`: Interactive credential setup
  - `interactive_setup()`: CLI wizard for OAuth authorization
  - `save_credentials()`: Save credentials to .env file
  - `get_auth_instructions()`: Display setup instructions

**Usage**:
```python
from linkedin_auth_setup import LinkedInAuthSetup

setup = LinkedInAuthSetup(client_id, client_secret)
credentials = setup.interactive_setup()
access_token, person_urn = credentials
setup.save_credentials(access_token, person_urn)
```

Or use the CLI script:
```bash
python setup_credentials.py <client_id> <client_secret>
```

### `orchestrator.py`
Main workflow orchestrator.

**Key Classes**:
- `LiveLinkInOrchestrator`: Coordinates entire workflow
  - `create_and_post_content()`: Full workflow execution
  - `schedule_posting()`: Setup daily scheduling
  - `run_once()`: Single execution
  - `run_interactive()`: Interactive CLI mode

## Testing

Run unit tests:
```bash
python -m pytest tests/
# or
python -m unittest discover tests/
```

Run specific test:
```bash
python -m unittest tests.test_linkedin_api.TestLinkedInAPI
```

## Troubleshooting

### Common Issues

**"Missing required environment variables"**
- Verify all credentials in `.env` file
- Check that the file is in the correct directory
- Run `python main.py --mode test` to verify

**"400 Bad Request" from LinkedIn API**
- Validate Person URN format: `urn:li:person:NUMBERS`
- Ensure `w_member_social` scope is enabled
- Check token expiration

**"401 Unauthorized"**
- Token has expired - generate new access token
- Verify token is correct in `.env`

**"429 Too Many Requests"**
- Rate limited - automatic retry in 2 seconds
- Check daily quota (150 requests/member)

**No images in posts**
- Verify article URLs are accessible
- Check image URL format
- Fallback to generated images enabled

### Debug Mode

Enable detailed logging:
```bash
python main.py --mode once --log-level DEBUG
```

Check logs in `linkedin_poster.log`

## Configuration Reference

### AI_TOPICS
Comma-separated list of topics to search. Examples:
```
AI,machine learning,GPT,neural networks,deep learning,generative AI,LLM
```

### POST_VISIBILITY
- `PUBLIC` - Visible to all LinkedIn users
- `CONNECTIONS` - Visible to 1st degree connections only

### POSTING_SCHEDULE
24-hour format time. Examples:
- `09:00` - Post at 9 AM
- `17:30` - Post at 5:30 PM

## Advanced Features

### Custom Image Generation
Modify `image_generator.py` to:
- Use DALL-E or Midjourney for AI-generated images
- Add custom branding/logos
- Create multi-image carousel posts

### Content Personalization
Enhance `ai_news_fetcher.py` to:
- Filter articles by source sentiment
- Rank articles by engagement potential
- Add relevant comments/analysis

### Analytics Integration
Extend `orchestrator.py` to:
- Track post engagement metrics
- Analyze which topics perform best
- Optimize posting schedule

## API Documentation References

- [LinkedIn Share on LinkedIn API](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/share-on-linkedin)
- [NewsAPI Documentation](https://newsapi.org/docs)
- [OAuth 2.0 Authentication](https://learn.microsoft.com/en-us/linkedin/shared/authentication/authentication)

## Limitations

- LinkedIn rate limits: 150 requests/member/day
- Image file size: < 10 MB
- Supported formats: JPG, PNG
- Post text limit: 3000 characters
- API response time: ~2-5 seconds per post

## Security Best Practices

1. **Never commit `.env` file** - Credentials are sensitive
2. **Use strong, unique tokens** - Rotate periodically
3. **Enable 2FA on LinkedIn** - Protect developer account
4. **Audit API permissions** - Only grant necessary scopes
5. **Monitor API usage** - Check for unusual activity
6. **Use environment variables** - Never hardcode credentials

## Contributing

To improve this project:
1. Add more sophisticated image generation
2. Implement content analysis/sentiment analysis
3. Add support for video posts
4. Create web dashboard for management
5. Add multi-language support

## License

This project is provided as-is for educational and personal use.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review LinkedIn API documentation
3. Check NewsAPI status
4. Enable DEBUG logging for more details

---

**Version**: 1.0.0  
**Last Updated**: 2026-03-02
