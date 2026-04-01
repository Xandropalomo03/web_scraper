import click
import re
from bs4 import BeautifulSoup
from spellchecker import SpellChecker
from urllib.parse import urljoin, urlparse
import asyncio
import aiohttp

# HTML WORD COUNT
def count_words_from_html(html: str) -> int:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    words = re.findall(r"\b\w+\b", text.lower())
    spell = SpellChecker()
    valid_words = [word for word in words if word in spell]
    return len(valid_words)

# SYNC CRAWLER
def sync_crawl(url, visited, max_depth, depth=0):
    if depth > max_depth or url in visited:
        return 0

    visited.add(url)

    try:
        import requests

        response = requests.get(url, timeout=5)

        # status code handling
        if response.status_code >= 400:
            return 0

        response.raise_for_status()

        total = count_words_from_html(response.text)

        soup = BeautifulSoup(response.text, "html.parser")

        for link in soup.find_all("a"):
            href = link.get("href")
            if href:
                absolute_url = urljoin(url, href)

                if urlparse(absolute_url).scheme in ("http", "https"):
                    total += sync_crawl(
                        absolute_url,
                        visited,
                        max_depth,
                        depth=depth + 1
                    )

        return total

    except requests.RequestException:
        return 0

# ASYNC CRAWLER
async def async_crawl(url, visited, max_depth, depth=0):
    if depth > max_depth or url in visited:
        return 0

    visited.add(url)

    try:
        timeout = aiohttp.ClientTimeout(total=10)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:

                # status code handling
                if response.status >= 400:
                    return 0

                html = await response.text()

        total = count_words_from_html(html)

        soup = BeautifulSoup(html, "html.parser")

        tasks = []

        for link in soup.find_all("a"):
            href = link.get("href")
            if href:
                absolute_url = urljoin(url, href)

                if urlparse(absolute_url).scheme in ("http", "https"):
                    tasks.append(
                        async_crawl(
                            absolute_url,
                            visited,
                            max_depth,
                            depth=depth + 1
                        )
                    )

        results = await asyncio.gather(*tasks, return_exceptions=True)

        for r in results:
            if isinstance(r, int):
                total += r

        return total

    except (aiohttp.ClientError, asyncio.TimeoutError):
        return 0

# CLI
@click.command()
@click.argument('url')
@click.option('--depth', default=1, help="Maximale zoekdiepte")
@click.option('--mode', type=click.Choice(['sync', 'async']), default='sync')
def fetch(url, depth, mode):
    visited = set()

    if mode == 'sync':
        total_words = sync_crawl(url, visited, max_depth=depth)
    else:
        total_words = asyncio.run(async_crawl(url, visited, max_depth=depth))

    click.echo(f"Totaal aantal woorden over alle pagina's: {total_words}")


if __name__ == '__main__':
    fetch()