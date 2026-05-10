import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fpdf import FPDF
from datetime import datetime, timedelta
import random
import os

## Generate synthetic social media data
random.seed(42)

days = 30
start_date = datetime.now() - timedelta(days=days)
dates = [start_date + timedelta(days=i) for i in range(days)]

data = {
    "date": dates,
    "followers": [10000 + i * 45 + random.randint(-20, 20) for i in range(days)],
    "impressions": [random.randint(8000, 15000) for _ in range(days)],
    "reach": [random.randint(5000, 10000) for _ in range(days)],
    "likes": [random.randint(300, 900) for _ in range(days)],
    "comments": [random.randint(20, 120) for _ in range(days)],
    "shares": [random.randint(10, 80) for _ in range(days)],
    "saves": [random.randint(50, 200) for _ in range(days)],
}

df = pd.DataFrame(data)
df["engagement"] = df["likes"] + df["comments"] + df["shares"] + df["saves"]
df["engagement_rate"] = (df["engagement"] / df["reach"] * 100).round(2)
df["date"] = pd.to_datetime(df["date"])
df.to_csv("data/social_media_data.csv", index=False)

## Split into current and previous week
curr_week = df[df["date"] >= df["date"].max() - timedelta(days=6)]
prev_week = df[(df["date"] >= df["date"].max() - timedelta(days=13)) &
               (df["date"] < df["date"].max() - timedelta(days=6))]

## KPIs
def get_kpis(d):
    return {
        "impressions": d["impressions"].sum(),
        "reach": d["reach"].sum(),
        "engagement": d["engagement"].sum(),
        "engagement_rate": d["engagement_rate"].mean(),
        "new_followers": d["followers"].max() - d["followers"].min(),
    }

ck = get_kpis(curr_week)
pk = get_kpis(prev_week)

def pct_change(a, b):
    if b == 0:
        return 0
    return (a - b) / b * 100

## Top 5 posts by engagement
top_posts = df.nlargest(5, "engagement")[["date", "likes", "comments", "shares", "engagement"]]

## Output folder
os.makedirs("output", exist_ok=True)

## Colors
DARK_BG = "#0D1117"
PINK = "#E91E8C"
PURPLE = "#7F77DD"
BLUE = "#378ADD"
GRAY = "#6B8FAF"
WHITE = "#FFFFFF"

## Chart 1 — Followers growth
fig, ax = plt.subplots(figsize=(10, 3.5))
fig.patch.set_facecolor(DARK_BG)
ax.set_facecolor(DARK_BG)

ax.fill_between(df["date"], df["followers"], alpha=0.2, color=PINK)
ax.plot(df["date"], df["followers"], color=PINK, linewidth=2.5)

ax.spines['bottom'].set_color("#1E2A3A")
ax.spines['left'].set_color("#1E2A3A")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(colors=GRAY, labelsize=8)
ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%b %d'))
plt.xticks(rotation=30)
ax.set_ylabel("Followers", color=GRAY, fontsize=9)
ax.set_title("Followers Growth (Last 30 Days)", color=WHITE, fontsize=11, pad=10)

plt.tight_layout()
plt.savefig("output/followers_growth.png", dpi=150, facecolor=DARK_BG)
plt.close()

## Chart 2 — Engagement rate
fig, ax = plt.subplots(figsize=(10, 3.5))
fig.patch.set_facecolor(DARK_BG)
ax.set_facecolor(DARK_BG)

ax.fill_between(df["date"], df["engagement_rate"], alpha=0.2, color=PURPLE)
ax.plot(df["date"], df["engagement_rate"], color=PURPLE, linewidth=2.5, marker='o', markersize=3)

ax.spines['bottom'].set_color("#1E2A3A")
ax.spines['left'].set_color("#1E2A3A")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(colors=GRAY, labelsize=8)
ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%b %d'))
plt.xticks(rotation=30)
ax.set_ylabel("Engagement Rate (%)", color=GRAY, fontsize=9)
ax.set_title("Engagement Rate (Last 30 Days)", color=WHITE, fontsize=11, pad=10)

plt.tight_layout()
plt.savefig("output/engagement_rate.png", dpi=150, facecolor=DARK_BG)
plt.close()

## Chart 3 — Engagement breakdown
fig, ax = plt.subplots(figsize=(10, 3.5))
fig.patch.set_facecolor(DARK_BG)
ax.set_facecolor(DARK_BG)

ax.bar(df["date"], df["likes"], color=PINK, alpha=0.8, label="Likes", width=0.6)
ax.bar(df["date"], df["comments"], color=PURPLE, alpha=0.8, label="Comments",
       bottom=df["likes"], width=0.6)
ax.bar(df["date"], df["shares"], color=BLUE, alpha=0.8, label="Shares",
       bottom=df["likes"] + df["comments"], width=0.6)

ax.spines['bottom'].set_color("#1E2A3A")
ax.spines['left'].set_color("#1E2A3A")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(colors=GRAY, labelsize=8)
ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%b %d'))
plt.xticks(rotation=30)
ax.set_ylabel("Count", color=GRAY, fontsize=9)
ax.set_title("Engagement Breakdown by Day", color=WHITE, fontsize=11, pad=10)
ax.legend(facecolor="#0D1117", labelcolor=GRAY, fontsize=8)

plt.tight_layout()
plt.savefig("output/engagement_breakdown.png", dpi=150, facecolor=DARK_BG)
plt.close()

## PDF Report Generation
class ReportPDF(FPDF):
    def header(self):
        self.set_fill_color(8, 12, 18)
        self.rect(0, 0, 210, 30, 'F')
        self.set_y(8)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, "Social Media Analytics Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(107, 143, 175)
        self.cell(0, 6, f"Last 30 Days  |  Generated: {datetime.now().strftime('%Y-%m-%d')}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def footer(self):
        self.set_y(-12)
        self.set_fill_color(8, 12, 18)
        self.rect(0, self.get_y(), 210, 15, 'F')
        self.set_font("Helvetica", "", 8)
        self.set_text_color(42, 74, 106)
        self.cell(0, 10, "Automated Social Media Report  |  Powered by Python", align="C")

## Create PDF
pdf = ReportPDF()
pdf.add_page()
pdf.set_auto_page_break(auto=True, margin=15)

## KPI section title
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(233, 30, 140)
pdf.cell(0, 8, "Weekly KPIs", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(233, 30, 140)
pdf.set_line_width(0.5)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)

## KPI card function
def kpi_card(x, y, label, value, change, color):
    r, g, b = color
    pdf.set_fill_color(15, 27, 40)
    pdf.set_draw_color(r, g, b)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, 58, 28, 'FD')
    pdf.set_fill_color(r, g, b)
    pdf.rect(x, y, 2, 28, 'F')
    pdf.set_xy(x+4, y+4)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(107, 143, 175)
    pdf.cell(52, 4, label.upper())
    pdf.set_xy(x+4, y+10)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(52, 7, value)
    arrow = "+" if change >= 0 else ""
    chg_color = (29, 158, 117) if change >= 0 else (220, 80, 80)
    pdf.set_xy(x+4, y+20)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*chg_color)
    pdf.cell(52, 4, f"{arrow}{change:.1f}% vs prev week")

## Draw KPI cards
y0 = pdf.get_y()
kpi_card(10,  y0, "Impressions",    f"{ck['impressions']:,}",       pct_change(ck['impressions'],    pk['impressions']),    (233, 30, 140))
kpi_card(72,  y0, "Reach",          f"{ck['reach']:,}",             pct_change(ck['reach'],          pk['reach']),          (127, 119, 221))
kpi_card(134, y0, "Engagement Rate",f"{ck['engagement_rate']:.1f}%",pct_change(ck['engagement_rate'],pk['engagement_rate']),(55, 138, 221))

pdf.set_y(y0 + 35)

## Followers growth chart
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(233, 30, 140)
pdf.cell(0, 8, "Followers Growth", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(233, 30, 140)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)
pdf.image("output/followers_growth.png", x=10, w=190)
pdf.ln(4)

## Engagement rate chart
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(233, 30, 140)
pdf.cell(0, 8, "Engagement Rate", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(233, 30, 140)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)
pdf.image("output/engagement_rate.png", x=10, w=190)
pdf.ln(4)

## Engagement breakdown chart
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(233, 30, 140)
pdf.cell(0, 8, "Engagement Breakdown", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(233, 30, 140)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)
pdf.image("output/engagement_breakdown.png", x=10, w=190)
pdf.ln(4)

## Top 5 posts table
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(233, 30, 140)
pdf.cell(0, 8, "Top 5 Posts by Engagement", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(233, 30, 140)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)

## Table header
pdf.set_fill_color(15, 27, 40)
pdf.set_text_color(107, 143, 175)
pdf.set_font("Helvetica", "B", 8)
pdf.cell(50, 7, "Date", fill=True)
pdf.cell(35, 7, "Likes", fill=True, align="R")
pdf.cell(35, 7, "Comments", fill=True, align="R")
pdf.cell(35, 7, "Shares", fill=True, align="R")
pdf.cell(35, 7, "Total", fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

## Table rows
row_colors = [(233,30,140),(127,119,221),(55,138,221),(233,30,140),(127,119,221)]
for i, (_, row) in enumerate(top_posts.iterrows()):
    r, g, b = row_colors[i]
    pdf.set_fill_color(10, 20, 30) if i % 2 == 0 else pdf.set_fill_color(12, 24, 36)
    pdf.set_text_color(r, g, b)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(50, 7, row["date"].strftime("%b %d, %Y"), fill=True)
    pdf.set_text_color(220, 220, 220)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(35, 7, f"{int(row['likes']):,}", fill=True, align="R")
    pdf.cell(35, 7, f"{int(row['comments']):,}", fill=True, align="R")
    pdf.cell(35, 7, f"{int(row['shares']):,}", fill=True, align="R")
    pdf.cell(35, 7, f"{int(row['engagement']):,}", fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

## Save PDF
pdf.output("output/social_media_report.pdf")