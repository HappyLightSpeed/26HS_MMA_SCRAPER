"""Stufe 3: Das Schema repariert sich selbst. Die KI kommt nur, wenn es bricht.

python 05_stufe3_schema_repariert_sich.py            # läuft mit schema.json, ohne KI
python 05_stufe3_schema_repariert_sich.py --kaputt   # spielt ein neues Design der Seite durch
"""
import asyncio
import csv
import json
import sys
from pathlib import Path

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, JsonCssExtractionStrategy

URL = "https://www.freepublicapis.com/tags/switzerland"
WAS = ("Jede API-Karte: Emoji, Name, Beschreibung, Anzahl Endpoints, API Health, Link. "
       "Der Link ist das href-Attribut der Karte selbst: dafür baseFields mit type attribute.")
BEISPIEL = {"emoji": "🌊", "title": "Aare.guru API", "description": "Public API for Aare river data",
            "endpoints": "3", "health": "95", "link": "/aareguru-api"}
PFLICHT = ["title", "health", "link"]   # diese Felder müssen gefüllt sein
ERGEBNISSE = Path(__file__).parent / "ergebnisse"
SCHEMA_DATEI = ERGEBNISSE / "schema.json"


def ist_kaputt(apis):
    """Kaputt, wenn nichts kommt oder bei mehr als der Hälfte ein Pflichtfeld fehlt."""
    if not apis:
        return True
    unvollstaendig = [a for a in apis if not all(a.get(f) for f in PFLICHT)]
    return len(unvollstaendig) > len(apis) / 2


async def neues_schema(html):
    from llm_config import PROVIDER, get_llm_config   # Key braucht es erst hier
    llm_config = get_llm_config()
    print(f"   {PROVIDER} schreibt ein neues Schema ...")
    return await JsonCssExtractionStrategy.agenerate_schema(
        html=html, query=WAS, target_json_example=json.dumps(BEISPIEL), llm_config=llm_config
    )


async def main():
    # 1) Seite holen (nur einmal, auch wenn repariert werden muss)
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=CrawlerRunConfig(wait_until="networkidle"))

    # 2) Gespeichertes Schema anwenden, ohne KI
    schema = json.loads(SCHEMA_DATEI.read_text(encoding="utf-8")) if SCHEMA_DATEI.exists() else None
    if schema and "--kaputt" in sys.argv:
        schema["baseSelector"] = "a.altes-design"   # so, als hätte die Seite ihr HTML geändert
    apis = JsonCssExtractionStrategy(schema).extract(URL, r.html) if schema else []
    print("1) Schema angewendet:", len(apis), "APIs" if schema else "(noch kein Schema)")

    # 3) Nur wenn es bricht: KI schreibt ein neues Schema, dann nochmals ohne KI anwenden
    if ist_kaputt(apis):
        print("2) Schema kaputt oder fehlt -> reparieren")
        schema = await neues_schema(r.html)
        apis = JsonCssExtractionStrategy(schema).extract(URL, r.html)
        if ist_kaputt(apis):
            sys.exit("   Reparatur hat nicht geklappt. Hier muss ein Mensch ran.")
        ERGEBNISSE.mkdir(exist_ok=True)
        SCHEMA_DATEI.write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")
        print("   Repariert:", len(apis), "APIs, neues Schema in ergebnisse/schema.json")
    else:
        print("2) Schema funktioniert, keine KI nötig")

    # 4) Speichern
    ERGEBNISSE.mkdir(exist_ok=True)
    felder = sorted({k for api in apis for k in api})
    with open(ERGEBNISSE / "swiss_apis.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=felder)
        writer.writeheader()
        writer.writerows(apis)
    print("3) Gespeichert: ergebnisse/swiss_apis.csv")


asyncio.run(main())
