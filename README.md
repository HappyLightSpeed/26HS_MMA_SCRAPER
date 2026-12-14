# Scraping mit Crawl4AI

Scraper für [freepublicapis.com](https://www.freepublicapis.com), in drei Stufen KI.

## Setup

> **Python 3.13, nicht 3.15.** Mit 3.15 bricht die Installation ab. `uv` lädt die richtige Version.

macOS:

```bash
brew install uv
git clone https://github.com/nickschnee/26HS_MMA_SCRAPER.git
cd 26HS_MMA_SCRAPER
uv venv --python 3.13
source .venv/bin/activate
uv pip install -r requirements.txt
crawl4ai-setup                  # Browser laden, dauert ein paar Minuten
python 01_markdown.py           # Test
```

Windows: [uv installieren](https://docs.astral.sh/uv/), dann dasselbe, aber `.venv\Scripts\activate`.

**Neues Terminal?** `cd 26HS_MMA_SCRAPER` und Umgebung aktivieren. `(.venv)` vor dem Prompt heisst: aktiv.

## Skripte

Ergebnisse landen in `ergebnisse/`.

| Datei | Was | Key? |
|---|---|---|
| `01_markdown.py` | Seite als Markdown | nein |
| `02_markdown_gefiltert.py` | dasselbe, ohne Navigation und Footer | nein |
| `03_stufe1_schema.py` | Stufe 1 · Ihr schreibt das Schema | nein |
| `04_stufe2_schema_generieren.py` | Stufe 2 · KI schreibt das Schema einmal | ja |
| `05_stufe3_schema_repariert_sich.py` | Stufe 3 · Schema repariert sich selbst | nur zum Reparieren |
| `06_show_more.py` | «Show more» klicken lassen | nein |

```bash
python 03_stufe1_schema.py
python 05_stufe3_schema_repariert_sich.py --kaputt
```

## Stufe 2 ohne Key

Claude Code schreibt das Schema:

```text
Schau dir das HTML von https://www.freepublicapis.com/tags/switzerland an und
schreib ein JsonCssExtractionStrategy-Schema für Crawl4AI mit den Feldern
emoji, title, description, endpoints, health und link.
Speichere es als ergebnisse/schema.json.
```

```bash
python 03_stufe1_schema.py ergebnisse/schema.json
```

## Key für 04 und 05

```bash
cp .env.example .env
```

`.env` öffnen, Key eintragen. Wird nie committet.

## Wenn's hakt

| Problem | Lösung |
|---|---|
| `no such file or directory: .../python3.13` | Alter Alias in `~/.zshrc`. Mit `type python` prüfen, Zeile löschen. |
| `Failed building wheel for fastuuid` | Python 3.15. Ordner `.venv` löschen, mit `--python 3.13` neu anlegen. |
| `crawl4ai-setup` schlägt fehl | `python -m playwright install --with-deps chromium` |
| 0 Einträge | `wait_until="networkidle"` fehlt: Die Seite war noch nicht fertig geladen. |
