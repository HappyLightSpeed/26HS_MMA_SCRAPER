"""Level 3: «Show more APIs» klicken lassen.   python 06_show_more.py"""
import asyncio
import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, JsonCssExtractionStrategy

URL = "https://www.freepublicapis.com/tags/all"
ZIEL = 200  # so viele Karten wollen wir mindestens
ERGEBNISSE = Path(__file__).parent / "ergebnisse"

# 1) Ohne Browser
html = requests.get(URL, headers={"User-Agent": "FHGR-Scraping-Kurs"}, timeout=30).text
print("requests:           ", len(BeautifulSoup(html, "html.parser").select("a.content-card")), "Karten")

# 2) Mit Browser: klicken, bis ZIEL erreicht ist
CLICK_JS = f"""
for (let i = 0; i < 10; i++) {{
  if (document.querySelectorAll('a.content-card').length >= {ZIEL}) break;
  const btn = [...document.querySelectorAll('button')].find(b => b.innerText.includes('Show more APIs'));
  if (!btn) break;
  btn.click();
  await new Promise(r => setTimeout(r, 1500));   // höflich warten
}}
"""

SCHEMA = {
    "name": "APIs",
    "baseSelector": "a.content-card",
    "baseFields": [{"name": "link", "type": "attribute", "attribute": "href"}],
    "fields": [
        {"name": "title",  "selector": "h2 span.text-xl", "type": "text"},
        {"name": "health", "selector": ".lower-end", "type": "regex", "pattern": r"(\d+)\s*API Health"},
    ],
}


async def main():
    config = CrawlerRunConfig(
        wait_until="networkidle",   # warten, bis JavaScript die Karten gebaut hat
        js_code=CLICK_JS,
        extraction_strategy=JsonCssExtractionStrategy(SCHEMA),
    )
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=config)
    apis = json.loads(r.extracted_content)
    print("Crawl4AI mit Klicks:", len(apis), "Karten")

    ERGEBNISSE.mkdir(exist_ok=True)
    (ERGEBNISSE / "all_apis.json").write_text(json.dumps(apis, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Gespeichert: ergebnisse/all_apis.json")


asyncio.run(main())
