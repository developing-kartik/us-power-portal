import datetime
import html
import json
import ssl
import urllib.request
import xml.etree.ElementTree as ET

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

FEEDS = [
    ("FERC News", "https://www.ferc.gov/news-events/news/feed"),
    ("EIA Today in Energy", "https://www.eia.gov/rss/todayinenergy.xml"),
]

def fetch_feeds():
    items = []
    for source, url in FEEDS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
                root = ET.fromstring(resp.read())
            for node in root.findall(".//item")[:5]:
                title = html.unescape((node.findtext("title") or "").strip())
                link = (node.findtext("link") or "").strip()
                pub_date = (node.findtext("pubDate") or "").strip()
                if title and link:
                    items.append({"source": source, "title": title, "link": link, "pub_date": pub_date})
        except Exception as exc:
            print(f"Feed warning ({source}): {exc}")
    return items

if __name__ == "__main__":
    payload = {
        "last_updated": datetime.datetime.now().strftime("%d %b %Y, %H:%M Local"),
        "utility_capacity_gw_end_2025": 1280.799,
        "planned_additions_2026_gw": 86.0,
        "queue_backlog_gw_est": 2060,
        "news": fetch_feeds(),
    }
    with open("us_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Wrote us_data.json ({len(payload['news'])} items)")
