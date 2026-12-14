"""Stufe 1: Ihr schreibt das Schema. Keine KI, kein Key.

python 03_stufe1_schema.py
python 03_stufe1_schema.py ergebnisse/schema.json   # Schema aus Stufe 2
"""
import asyncio
import csv
import json
import sys
from pathlib import Path

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, JsonCssExtractionStrategy

URL = "https://www.freepublicapis.com/tags/switzerland"
ERGEBNISSE = Path(__file__).parent / "ergebnisse"

SCHEMA = {
    "name": "APIs",
    "baseSelector": "a.content-card",            # jede API ist eine Karte
    "baseFields": [                              # Felder der Karte selbst
        {"name": "link", "type": "attribute", "attribute": "href"},
    ],
    "fields": [                                  # Felder innerhalb der Karte
        {"name": "emoji",       "selector": "h2 span.text-4xl", "type": "text"},
        {"name": "title",       "selector": "h2 span.text-xl",  "type": "text"},
        {"name": "description", "selector": "p",                "type": "text"},
        {"name": "endpoints",   "selector": ".lower-end", "type": "regex", "pattern": r"(\d+)\s*Endpoint"},
        {"name": "health",      "selector": ".lower-end", "type": "regex", "pattern": r"(\d+)\s*API Health"},
    ],
}


async def main():
    schema = SCHEMA
    if len(sys.argv) > 1:
        schema = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print("Schema aus", sys.argv[1])

    config = CrawlerRunConfig(
        wait_until="networkidle",   # warten, bis JavaScript die Karten gebaut hat
        extraction_strategy=JsonCssExtractionStrategy(schema),
    )
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=config)

    apis = json.loads(r.extracted_content)
    print(len(apis), "APIs gefunden")
    for api in apis[:3]:
        print(" ", api)

    ERGEBNISSE.mkdir(exist_ok=True)
    datei = ERGEBNISSE / "swiss_apis.csv"
    felder = sorted({k for api in apis for k in api})
    with open(datei, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=felder)
        writer.writeheader()
        writer.writerows(apis)
    print("Gespeichert:", datei.relative_to(Path(__file__).parent))


asyncio.run(main())
