import requests
from bs4 import BeautifulSoup

def scrape_headlines(url):
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
    except Exception as e:
        print("Error fetching the page:", e)
        return

    soup = BeautifulSoup(response.text, "html.parser")

    headline_tags = soup.find_all(['h1', 'h2', 'h3'])
    headlines = []

    for tag in headline_tags:
        text = tag.get_text(strip=True)
        if text and len(text.split()) > 3:
            headlines.append(text)

    if not headlines:
        print("No headlines found.")
        return

    print("\n📰 Found Headlines:")
    for h in headlines:
        print("•", h)

url = input("Enter news website URL (e.g. https://www.bbc.com/news): ")
scrape_headlines(url)
