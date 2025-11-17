# main.py
"""
Simple News Headline Scraper
Requirements: requests, beautifulsoup4
Usage: python main.py
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import sys
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; NewsScraper/1.0; +https://example.com/bot)"
}

def check_robots_allowed(base_url, path="/"):
    try:
        robots_url = urljoin(base_url, "/robots.txt")
        r = requests.get(robots_url, headers=HEADERS, timeout=6)
        if r.status_code != 200:
            return True  # no robots.txt, proceed carefully
        txt = r.text.lower()
        # Very simple check: if "disallow: /" appears for all, block
        # This is not a full parser but good enough for this task.
        lines = [line.strip() for line in txt.splitlines() if line.strip()]
        for line in lines:
            if line.startswith("user-agent:") and ("*" in line or "newscraper" in line):
                # look ahead for disallow line
                # find index
                idx = lines.index(line)
                if idx + 1 < len(lines):
                    next_line = lines[idx+1]
                    if next_line.startswith("disallow:") and next_line.split(":",1)[1].strip() == "/":
                        return False
        return True
    except Exception:
        return True

def fetch_html(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
    except requests.exceptions.RequestException as e:
        print("Network error:", e)
        return None
    if r.status_code != 200:
        print(f"Failed to fetch page. HTTP status: {r.status_code}")
        return None
    return r.text

def extract_headlines(html, base_domain):
    soup = BeautifulSoup(html, "html.parser")
    texts = []

    # collect from common headline tags
    for tag in soup.find_all(["h1","h2","h3"]):
        t = tag.get_text(separator=" ", strip=True)
        if t:
            texts.append(t)

    # collect from anchor tags that look like headlines (has long text)
    for a in soup.find_all("a"):
        t = a.get_text(separator=" ", strip=True)
        href = a.get("href") or ""
        if not t:
            continue
        # heuristic filters: length and not just navigation
        if len(t) >= 30 and (href.startswith("/") or base_domain in href or href.startswith("http")):
            texts.append(t)

    # also add <title> as last resort
    title_tag = soup.title
    if title_tag:
        t = title_tag.get_text(strip=True)
        if t:
            texts.append(t)

    # deduplicate while preserving order
    seen = set()
    headlines = []
    for s in texts:
        if s in seen:
            continue
        seen.add(s)
        # further filter: ignore very short nav-like text
        if len(s) < 10:
            continue
        headlines.append(s)

    return headlines

def save_headlines(headlines, filename="headlines.txt", limit=20):
    with open(filename, "w", encoding="utf-8") as f:
        for i, h in enumerate(headlines[:limit], start=1):
            f.write(f"{i}. {h}\n")
    print(f"Saved {min(len(headlines), limit)} headlines to {filename}")

def main():
    print("Simple News Headline Scraper")
    url = input("Enter news website URL (e.g. https://www.bbc.com/news): ").strip()
    if not url:
        print("No URL provided. Exiting.")
        sys.exit(1)

    parsed = urlparse(url)
    if not parsed.scheme:
        url = "https://" + url
        parsed = urlparse(url)

    base = f"{parsed.scheme}://{parsed.netloc}"

    allowed = check_robots_allowed(base)
    if not allowed:
        print("robots.txt prohibits scraping the site. Do not proceed.")
        sys.exit(1)

    html = fetch_html(url)
    if not html:
        sys.exit(1)

    headlines = extract_headlines(html, parsed.netloc)
    if not headlines:
        print("No headlines found with heuristics. You can try a different site.")
        sys.exit(0)

    # print to screen
    print("\nTop headlines found:")
    for i, h in enumerate(headlines[:20], start=1):
        print(f"{i}. {h}")

    save_headlines(headlines, filename="headlines.txt", limit=20)

if '_name_' == "_main_":
    main()