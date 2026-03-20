## LinkedIn Content Automation Project Setup

This project automates the creation and posting of AI-related content to LinkedIn.

### Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure credentials** in `.env`:
   ```bash
   cp config/example.env .env
   # Edit .env with your LinkedIn credentials and API keys
   ```

3. **Run in interactive mode**:
   ```bash
   python main.py --mode interactive
   ```

### Project Files

- **src/config.py** - Configuration management
- **src/ai_news_fetcher.py** - Fetch latest AI news
- **src/image_generator.py** - Generate/fetch images
- **src/linkedin_api.py** - LinkedIn API integration
- **src/orchestrator.py** - Main workflow controller
- **main.py** - Entry point

### Key Features

✓ Automatically fetches latest AI/ML news  
✓ Generates branded images with text overlays  
✓ Posts to LinkedIn with images and hashtags  
✓ Scheduled daily posting support  
✓ Comprehensive error handling and retries  
✓ Interactive CLI interface  

### Next Steps

1. Get LinkedIn API credentials from https://www.linkedin.com/developers
2. Get NewsAPI key from https://newsapi.org
3. Configure `.env` file with your credentials
4. Run `python main.py --mode test` to verify setup
5. Start posting with `python main.py --mode once`

See [README.md](README.md) for comprehensive documentation.
