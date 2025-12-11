import yfinance as yf
import pandas as pd
import feedparser
import os
import requests
from io import BytesIO

# --- Setup ---
output_folder = 'data'
os.makedirs(output_folder, exist_ok=True)

# --- Part 1: Fetch AAPL Prices ---
import time
import yfinance as yf

symbol = "AAPL"

max_retries = 5
wait = 5  # seconds

for attempt in range(1, max_retries + 1):
    try:
        TrueData = yf.download(symbol, period="5d", interval="1d")
        if not TrueData.empty:
            break
    except Exception as e:
        print(f"Attempt {attempt}: {e}")

    print(f"Rate-limited. Waiting {wait} seconds...")
    time.sleep(wait)
    wait *= 2  # exponential backoff

if TrueData.empty:
    print("Failed after retries: No data downloaded.")
else:
    TrueData.to_csv(os.path.join(output_folder, "aapl_prices.csv"))
    print("Stock prices saved.")


# --- Part 2: Fetch Headlines (Robust Method) ---
# We use a generic 'Business' feed from Yahoo
rss_url = "https://finance.yahoo.com/news/rssindex"
print(f"\nFetching headlines from {rss_url}...")

# 1. Define browser headers to avoid being blocked
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    # 2. Fetch the raw XML content first using requests
    response = requests.get(rss_url, headers=headers, timeout=10)
    response.raise_for_status()  # Check for HTTP errors

    # 3. Parse the content with feedparser
    feed = feedparser.parse(BytesIO(response.content))

    headlines = []
    if feed.entries:
        for entry in feed.entries[:10]:
            headlines.append({
                "Title": entry.title,
                "Published": entry.get("published", "N/A"),
                "Link": entry.link
            })

        df_headlines = pd.DataFrame(headlines)
        news_filename = os.path.join(output_folder, 'yahoo_headlines.csv')

        try:
            df_headlines.to_csv(news_filename, index=False)
            print(f"✅ Headlines saved to: {news_filename}")
        except PermissionError:
            print(f"❌ ERROR: Could not save '{news_filename}'. Close the file in Excel.")
    else:
        print("❌ Feed parsed, but no entries found (Check URL or Feed structure).")

except Exception as e:
    print(f"❌ Error fetching RSS feed: {e}")