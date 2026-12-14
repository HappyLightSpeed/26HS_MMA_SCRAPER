"""Dieselbe Seite, ohne Navigation und Footer.   python 02_markdown_gefiltert.py"""
import asyncio

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, DefaultMarkdownGenerator, PruningContentFilterLXML

URL = "https://www.freepublicapis.com"


async def main():
    config = CrawlerRunConfig(
        wait_until="networkidle",   # warten, bis die Seite fertig geladen ist
        markdown_generator=DefaultMarkdownGenerator(content_filter=PruningContentFilterLXML())
    )
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=config)

    print(r.markdown.fit_markdown)
    print("\nalles:    ", len(r.markdown.raw_markdown.splitlines()), "Zeilen")
    print("gefiltert:", len(r.markdown.fit_markdown.splitlines()), "Zeilen")


asyncio.run(main())
