import cloudscraper
from bs4 import BeautifulSoup
import json
import sys

MATCH_ID = sys.argv[1] if len(sys.argv) > 1 else "2784791"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Referer": "https://vip.titan007.com/",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
}

scraper = cloudscraper.create_scraper()

def fetch(url):
    resp = scraper.get(url, headers=HEADERS, timeout=20)
    resp.encoding = "gb2312"
    return resp.text

def parse_asian(html):
    soup = BeautifulSoup(html, "lxml")
    rows = []
    table = soup.find("table", {"id": "tb_asia"}) or soup.find("table", class_=lambda c: c and "asia" in c.lower())
    if not table:
        # fallback: find all tables and pick the largest
        tables = soup.find_all("table")
        table = max(tables, key=lambda t: len(t.find_all("tr")), default=None)
    if not table:
        return rows
    for tr in table.find_all("tr"):
        tds = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
        if tds:
            rows.append(tds)
    return rows

def parse_european(html):
    soup = BeautifulSoup(html, "lxml")
    rows = []
    table = soup.find("table", {"id": "tb_euro"}) or soup.find("table", class_=lambda c: c and "euro" in c.lower())
    if not table:
        tables = soup.find_all("table")
        if len(tables) > 1:
            table = tables[1]
    if not table:
        return rows
    for tr in table.find_all("tr"):
        tds = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
        if tds:
            rows.append(tds)
    return rows

def main():
    asian_url = f"https://vip.titan007.com/AsianOdds_n.aspx?id={MATCH_ID}&l=0"
    euro_url  = f"https://vip.titan007.com/europeanOdds_n.aspx?id={MATCH_ID}&l=0"

    print(f"Fetching Asian Handicap odds for match {MATCH_ID}...")
    asian_html = fetch(asian_url)
    print(f"Fetching European odds for match {MATCH_ID}...")
    euro_html  = fetch(euro_url)

    # Save raw HTML for inspection if needed
    with open(f"raw_asian_{MATCH_ID}.html", "w", encoding="utf-8") as f:
        f.write(asian_html)
    with open(f"raw_euro_{MATCH_ID}.html", "w", encoding="utf-8") as f:
        f.write(euro_html)

    asian_rows = parse_asian(asian_html)
    euro_rows  = parse_european(euro_html)

    result = {
        "match_id": MATCH_ID,
        "asian_handicap": asian_rows,
        "european_1x2": euro_rows,
    }

    out_file = f"odds_{MATCH_ID}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n=== ASIAN HANDICAP ({len(asian_rows)} rows) ===")
    for row in asian_rows[:5]:
        print(row)
    print("...")

    print(f"\n=== EUROPEAN 1X2 ({len(euro_rows)} rows) ===")
    for row in euro_rows[:5]:
        print(row)
    print("...")

    print(f"\nFull data saved to {out_file}")
    print(f"Raw HTML saved to raw_asian_{MATCH_ID}.html and raw_euro_{MATCH_ID}.html")

if __name__ == "__main__":
    main()
