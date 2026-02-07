# Chelsea FC Daily News Dashboard

Automatically fetches Chelsea FC news from the past 24 hours, categorizes articles, and sends a styled HTML email dashboard daily at 8:00 AM.

## Features

- Fetches news via NewsAPI.org (past 24h)
- Auto-categorizes into: Transfers, Match Results, Injuries, Rumors, Manager Updates, Club News
- Highlights top 5 most popular articles
- Visual bar chart showing category distribution
- Styled HTML email sent via SendGrid

## Setup

### 1. Get API Keys

**NewsAPI.org** (free tier — 100 requests/day):
1. Go to https://newsapi.org/register
2. Sign up and copy your API key

**SendGrid** (free tier — 100 emails/day):
1. Go to https://signup.sendgrid.com/
2. Create an account
3. Go to Settings > API Keys > Create API Key (Full Access)
4. Go to Settings > Sender Authentication > verify a sender email address

### 2. Install Dependencies

```bash
cd chelsea-news-dashboard
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment

Edit the `.env` file with your API keys:

```bash
NEWSAPI_KEY=your_actual_newsapi_key
SENDGRID_API_KEY=your_actual_sendgrid_key
SENDGRID_FROM_EMAIL=your_verified_sender@example.com
TO_EMAIL=pavelbolo@gmail.com
```

### 4. Test Run

```bash
source venv/bin/activate
python main.py
```

### 5. Schedule Daily Execution (macOS)

Copy the launchd plist and load it:

```bash
cp com.chelsea-news.daily.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.chelsea-news.daily.plist
```

This will run the script every day at 8:00 AM.

To unload:
```bash
launchctl unload ~/Library/LaunchAgents/com.chelsea-news.daily.plist
```

To run immediately for testing:
```bash
launchctl start com.chelsea-news.daily
```

Check logs:
```bash
cat logs/stdout.log
cat logs/stderr.log
```

## Project Structure

```
chelsea-news-dashboard/
├── main.py              # Main orchestrator
├── news_fetcher.py      # NewsAPI integration
├── categorizer.py       # Article categorization logic
├── email_sender.py      # SendGrid email sender
├── templates/
│   └── dashboard.html   # Jinja2 HTML email template
├── logs/                # Stdout/stderr logs from launchd
├── requirements.txt     # Python dependencies
├── .env                 # API keys (not committed)
├── .env.example         # Template for .env
├── .gitignore
├── com.chelsea-news.daily.plist  # macOS launchd schedule
└── README.md
```
