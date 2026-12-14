"""Stufe 2: KI schreibt das Schema einmal. Braucht einen Key in .env.

python 04_stufe2_schema_generieren.py
python 03_stufe1_schema.py ergebnisse/schema.json
"""
import asyncio
import json
from pathlib import Path

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, JsonCssExtractionStrategy

from llm_config import PROVIDER, get_llm_config

URL = "https://www.freepublicapis.com/tags/switzerland"
WAS = ("Jede API-Karte: Emoji, Name, Beschreibung, Anzahl Endpoints, API Health, Link. "
       "Der Link ist das href-Attribut der Karte selbst: dafür baseFields mit type attribute.")
BEISPIEL = {"emoji": "🌊", "title": "Aare.guru API", "description": "Public API for Aare river data",
            "endpoints": "3", "health": "95", "link": "/aareguru-api"}   # so sollen die Felder heissen
ERGEBNISSE = Path(__file__).parent / "ergebnisse"


async def main():
    llm_config = get_llm_config()   # bricht ab, wenn kein Key da ist

    # 1) Seite holen, warten, bis JavaScript die Karten gebaut hat
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=CrawlerRunConfig(wait_until="networkidle"))
    print("1) HTML geholt:", len(r.html), "Zeichen")

    # 2) KI bekommt HTML + WAS + BEISPIEL und schreibt ein Schema. Crawl4AI testet es
    #    am HTML und schickt es zur Verbesserung zurück, wenn Felder leer bleiben.
    print(f"2) {PROVIDER} schreibt das Schema ...")
    schema = await JsonCssExtractionStrategy.agenerate_schema(
        html=r.html, query=WAS, target_json_example=json.dumps(BEISPIEL), llm_config=llm_config
    )
    print(json.dumps(schema, indent=2, ensure_ascii=False))

    # 3) Schema speichern. Ab hier braucht es keine KI mehr.
    ERGEBNISSE.mkdir(exist_ok=True)
    (ERGEBNISSE / "schema.json").write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")
    print("3) Gespeichert: ergebnisse/schema.json")
    print("   Weiter mit:  python 03_stufe1_schema.py ergebnisse/schema.json")


asyncio.run(main())
