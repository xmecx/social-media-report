# Social Media Analytics Report Generator

Automated monthly PDF report generator for social media analytics built with Python.

## What it does

Generates synthetic Instagram/TikTok style data and produces a professional PDF report with:
- Weekly KPIs: Impressions, Reach, Engagement Rate vs previous week
- Followers growth chart (30 days)
- Engagement rate trend
- Engagement breakdown by day (Likes, Comments, Shares)
- Top 5 posts by engagement

## Tech Stack

- Python
- Pandas — data processing
- Matplotlib — chart generation
- FPDF2 — PDF generation

## How to run

1. Clone the repo
2. Install dependencies:
   pip install -r requirements.txt
3. Run:
   python report_generator.py
4. Find the report in output/social_media_report.pdf

## Project Structure

social-media-report/
├── data/                  # Generated CSV data
├── output/                # Generated charts and PDF
├── report_generator.py    # Main script
├── requirements.txt
└── README.md