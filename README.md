# Recurly T3 Support Operations POC

A Streamlit dashboard demonstrating Tier 3 support engineering capabilities for a subscription billing platform. Built to showcase escalation management, API health monitoring, bug reproduction tracking, SLA compliance metrics, and automated knowledge base generation.

## Features

### 1. Tier Escalation Queue
- Real-time view of support tickets across T1, T2, and T3 tiers
- Priority-based triage with SLA tracking
- Escalation routing with reason tracking
- Filter by tier, status, and priority
- Issue category analysis

### 2. API Health Monitor
- REST endpoint status checks for billing platform APIs
- Response time tracking and uptime percentage
- HTTP status code distribution analysis
- Error log with affected service identification
- Per-endpoint health summary

### 3. Bug Reproduction Tracker
- Track bugs reproduced by T3 support for engineering handoff
- Reproduction steps documentation
- JSON payload samples for API-related bugs
- Severity and status workflow tracking
- Deep dive view with full bug details

### 4. SLA Compliance Dashboard
- Daily SLA compliance trend against 95% target
- KPI tracking: resolution time, CSAT score, escalation rate
- Bugs reproduced and QA reviews completed daily
- Customer satisfaction trend analysis

### 5. Knowledge Base Generator
- Auto-generate documentation from resolved ticket patterns
- Pre-built templates for common T3 support scenarios
- Category-based article drafting
- Download generated articles as Markdown
- Team enablement through structured documentation

## Tech Stack

- **Python** - Core application logic
- **Streamlit** - Web dashboard framework
- **Pandas** - Data manipulation and analysis
- **Plotly** - Interactive charts and visualisations

## Quick Start

```bash
# Clone the repository
git clone https://github.com/nivedithac01/recurly-t3-support-ops-poc.git
cd recurly-t3-support-ops-poc

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

## Project Structure

```
recurly-t3-support-ops-poc/
├── app.py                # Main Streamlit dashboard application
├── data_generator.py     # Mock data generation for all dashboard panels
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Author

**Niveditha Cherukuri**
- GitHub: [nivedithac01](https://github.com/nivedithac01)
- LinkedIn: [niveditha-cherukuri](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5)
