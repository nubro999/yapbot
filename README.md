# Kaito YAP Post Generator Bot

AI-powered crypto content creation bot for Kaito YAP rewards system. Automatically researches trending topics from X and Reddit, then generates optimized posts using OpenAI GPT-4o.

## Features

- **Automated Research**: Collects data from X (Twitter) and Reddit about specified blockchain projects
- **AI Content Generation**: Uses OpenAI GPT-4o to create engaging posts
- **YAP Score Optimization**: Automatically optimizes content for Kaito YAP rewards
- **Multiple Styles**: Supports both analytical and humorous content types
- **Flexible Length**: Generate short, medium, or long posts
- **Trend Analysis**: Identifies trending topics and sentiment

## Supported Chains

- Monad
- Allora Network
- Sonic
- Mira Network

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd yapbot
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

## Configuration

### Required API Keys

1. **OpenAI API Key**
   - Get it from: https://platform.openai.com/api-keys
   - Add to `.env`: `OPENAI_API_KEY=sk-...`

2. **X (Twitter) API Credentials**
   - Apply at: https://developer.twitter.com/
   - Required: Bearer Token, API Key, API Secret, Access Token, Access Token Secret
   - Add to `.env`

3. **Reddit API Credentials**
   - Create an app at: https://www.reddit.com/prefs/apps
   - Required: Client ID, Client Secret
   - Add to `.env`

### Validate Configuration

```bash
python main.py --validate
```

## Usage

### Interactive Mode

```bash
python main.py
```

Follow the prompts to select:
- Chain (monad/allora/sonic/mira)
- Length (short/medium/long)
- Type (analysis/humor)

### CLI Mode

```bash
# Analysis post for Monad (medium length)
python main.py --chain monad --length medium --type analysis

# Humorous post for Allora (short)
python main.py -c allora -l short -t humor
```

## Project Structure

```
yapbot/
├── config/                 # Configuration files
│   ├── chains.py          # Chain configurations
│   ├── accounts.py        # X account lists
│   └── settings.py        # API keys and settings
├── src/
│   ├── collectors/        # Data collection modules
│   │   ├── x_collector.py
│   │   ├── reddit_collector.py
│   │   └── kaito_scraper.py
│   ├── research/          # Research and analysis
│   │   ├── chain_researcher.py
│   │   ├── trend_analyzer.py
│   │   └── data_aggregator.py
│   ├── generators/        # Content generation
│   │   ├── post_generator.py
│   │   └── yap_optimizer.py
│   └── utils/             # Utilities
│       ├── logger.py
│       ├── rate_limiter.py
│       └── validators.py
├── templates/             # AI prompt templates
│   ├── analysis_template.txt
│   └── humor_template.txt
├── data/                  # Data storage (auto-created)
├── main.py               # Main entry point
└── requirements.txt      # Python dependencies
```

## How It Works

1. **Research Phase**:
   - Collects recent posts from X accounts related to the chain
   - Searches Reddit for discussions and news
   - Fetches Kaito metrics and trending topics

2. **Analysis Phase**:
   - Extracts keywords and hashtags
   - Performs sentiment analysis
   - Identifies trending topics
   - Analyzes engagement metrics

3. **Generation Phase**:
   - Loads appropriate template (analysis/humor)
   - Constructs AI prompt with research data
   - Calls OpenAI GPT-4o API
   - Optimizes content for YAP score

4. **Validation Phase**:
   - Checks length requirements
   - Validates hashtag usage
   - Assesses content quality
   - Estimates YAP score

## Content Types

### Analysis
- Professional, data-driven tone
- Includes metrics and insights
- 2-3 relevant hashtags
- Focus on trends and market analysis

### Humor
- Casual, engaging tone
- Relatable crypto culture references
- 1-2 fun hashtags
- Mix of entertainment and information

## Length Options

- **Short**: 100-150 characters (concise)
- **Medium**: 200-280 characters (balanced)
- **Long**: 350-400 characters (detailed)

## API Rate Limits

The bot automatically handles rate limiting for:
- X API: 180 requests per 15 minutes
- Reddit API: 60 requests per minute
- OpenAI API: Tier-dependent (default: 500/min)

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black src/ config/
```

### Type Checking

```bash
mypy src/
```

## Troubleshooting

### "Missing required environment variables"
- Check that `.env` file exists and contains all required API keys
- Run `python main.py --validate` to verify configuration

### X API Authentication Error
- Verify all 4 X API credentials are correct
- Check API access level (need Read permissions)

### OpenAI Rate Limit
- Upgrade OpenAI tier or reduce request frequency
- Check current usage at https://platform.openai.com/usage

### Reddit API Issues
- Ensure Reddit app is set to "script" type
- Verify Client ID and Secret are correct

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Disclaimer

This bot is for educational and research purposes. Always verify generated content before posting. Follow platform guidelines and terms of service when using this tool.

## Support

For issues or questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review API documentation links above

---

Built with OpenAI GPT-4o, Tweepy, and PRAW
