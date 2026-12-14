# Scraping mit Crawl4AI

Scraper für [freepublicapis.com](https://www.freepublicapis.com) mit [Crawl4AI](https://docs.crawl4ai.com/).

## Setup

Python 3.13 (nicht 3.15, dort bricht die Installation ab).

```bash
brew install uv                       # Windows: https://docs.astral.sh/uv/
git clone https://github.com/nickschnee/26HS_MMA_SCRAPER.git
cd 26HS_MMA_SCRAPER
uv venv --python 3.13
source .venv/bin/activate             # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
crawl4ai-setup                        # lädt den Browser
```

Für 04 und 05 einen API-Key eintragen:

```bash
cp .env.example .env
```

Ergebnisse landen in `ergebnisse/`. Alle Skripte warten mit `wait_until="networkidle"`, bis die Seite fertig geladen ist. Ohne das fehlen oft alle Einträge.

## Skripte

### `01_markdown.py`

Lädt die Startseite im Browser und gibt sie als Markdown aus.

### `02_markdown_gefiltert.py`

Wie 01, aber mit `PruningContentFilterLXML`: Blöcke mit wenig Text und vielen Links (Navigation, Footer) fallen weg. Gibt das gefilterte Markdown und die Zeilenzahl vorher/nachher aus.

### `03_stufe1_schema.py`

Lädt `/tags/switzerland` und zieht mit einem von Hand geschriebenen CSS-Schema (`JsonCssExtractionStrategy`) pro API-Karte Emoji, Titel, Beschreibung, Endpoints, Health und Link heraus. Speichert `ergebnisse/swiss_apis.csv`. Kein Key nötig.

```bash
python 03_stufe1_schema.py                          # Schema aus dem Skript
python 03_stufe1_schema.py ergebnisse/schema.json   # Schema aus einer Datei
```

### `04_stufe2_schema_generieren.py`

Lädt `/tags/switzerland` und gibt HTML, Feldbeschreibung und ein Beispiel-JSON an das Sprachmodell (`agenerate_schema`). Das Modell schreibt das CSS-Schema, Crawl4AI testet es am HTML und lässt es bei leeren Feldern nachbessern. Speichert `ergebnisse/schema.json`. Danach läuft 03 mit diesem Schema ohne KI. Braucht Key.

### `05_stufe3_schema_repariert_sich.py`

Lädt `/tags/switzerland` und wendet `ergebnisse/schema.json` an. Kommen 0 Einträge oder fehlen bei mehr als der Hälfte `title`, `health` oder `link`, schreibt das Sprachmodell ein neues Schema. Das Skript prüft es und speichert es nur, wenn es funktioniert. Speichert `ergebnisse/swiss_apis.csv`. Key nur für die Reparatur nötig.

```bash
python 05_stufe3_schema_repariert_sich.py            # normaler Lauf
python 05_stufe3_schema_repariert_sich.py --kaputt   # simuliert ein geändertes Design
```

### `06_show_more.py`

Zählt die Karten auf `/tags/all` zweimal: mit `requests` (nur HTML, 48 Karten) und mit Crawl4AI, das per JavaScript auf «Show more APIs» klickt, bis mindestens 200 Karten da sind. Speichert Titel, Health und Link als `ergebnisse/all_apis.json`.

### `llm_config.py`

Liest `.env` und baut die Modell-Einstellung für 04 und 05. Standard: `openai/gpt-6-luna`.

## Wenn's hakt

| Problem | Lösung |
|---|---|
| `no such file or directory: .../python3.13` | Alter Alias in `~/.zshrc`. Mit `type python` prüfen, Zeile löschen. |
| `Failed building wheel for fastuuid` | Python 3.15. `.venv` löschen, mit `--python 3.13` neu anlegen. |
| `crawl4ai-setup` schlägt fehl | `python -m playwright install --with-deps chromium` |
