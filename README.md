# 🎯 Grant Hunter - AI-Powered Grant Discovery & Submission System

A fully automated grant hunting system that:
1. Collects your demographics once
2. Scrapes grants daily
3. Scores and selects the top 3 most compatible grants
4. Automatically drafts proposals using AI
5. Waits for your approval
6. Submits the final application

## 📁 Project Structure

```
grant-hunter/
├── data/
│   ├── profiles/       # User profile data
│   ├── grants/         # Scraped grant opportunities
│   ├── drafts/         # Draft proposals
│   └── submissions/    # Submitted applications
├── scripts/
│   ├── scrapers/       # Grant scraping scripts
│   ├── processors/     # Matching and drafting
│   └── submitters/     # Submission handlers
├── logs/               # Activity logs
├── run_daily_grant_hunter.py  # Main orchestration script
└── requirements.txt    # Python dependencies
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd ~/grant-hunter
pip3 install -r requirements.txt
```

### 2. Configure Environment

```bash
# Edit .env file with your API keys
nano .env
```

Add your OpenAI API key and email credentials.

### 3. Setup Profile

```bash
python3 run_daily_grant_hunter.py --setup
```

### 4. Run Full Workflow

```bash
python3 run_daily_grant_hunter.py --run
```

## 📋 Commands

| Command | Description |
|---------|-------------|
| `--setup` | Initial demographics setup (run once) |
| `--run` | Run full workflow with interaction |
| `--silent` | Run automated daily scan |
| `--schedule` | Schedule daily runs (keeps terminal open) |
| `--step scrape` | Only scrape grants |
| `--step match` | Only run matching |
| `--step draft` | Only draft proposal |
| `--step submit` | Only submit approved proposal |

## 📊 Status Dashboard

View current status anytime:

```bash
python3 scripts/status_dashboard.py
```

## 🔄 Daily Automation

### Option 1: Schedule Script (Python)

```bash
python3 run_daily_grant_hunter.py --schedule
```

### Option 2: Cron Job

```bash
crontab -e
```

Add this line to run daily at 8:00 AM:

```
0 8 * * * cd /path/to/grant-hunter && /usr/local/bin/python3 run_daily_grant_hunter.py --silent >> logs/cron.log 2>&1
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# OpenAI API Key (for AI-powered proposals)
OPENAI_API_KEY=your_key_here

# Email configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
```

### User Profile

Your profile is stored in `data/profiles/user_profile.json` and includes:
- Personal/organization information
- Applicant type
- Areas of interest
- Funding needs
- Keywords for matching

## 📝 Workflow

1. **Scrape**: Collects grants from Grants.gov and foundations
2. **Match**: Scores each grant against your profile (0-100)
3. **Select**: Picks top 3 matches, selects best one
4. **Draft**: AI generates tailored proposal
5. **Approve**: You review and approve
6. **Submit**: Delivers application via email or web

## 🛠️ Troubleshooting

### No grants found
- Grants.gov API may require authentication
- Foundation scraper provides simulated data for testing

### AI drafting failed
- Check OPENAI_API_KEY in .env
- Install openai package: `pip install openai`

### Email submission failed
- Use Gmail App Password, not regular password
- Enable "Less secure app access" or use OAuth

## 📄 License

MIT License - Feel free to modify and distribute.

## ⚠️ Disclaimer

This tool assists with grant discovery and proposal drafting. Always:
- Review proposals carefully before submission
- Verify grant eligibility requirements
- Follow each grantor's specific submission guidelines
- Never submit false information
