"""Eine Webseite als Markdown.   python 01_markdown.py"""
import asyncio

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig

URL = "https://www.freepublicapis.com"


async def main():
    async with AsyncWebCrawler() as crawler:
        r = await crawler.arun(url=URL, config=CrawlerRunConfig(wait_until="networkidle"))
    print(r.markdown)


asyncio.run(main())
