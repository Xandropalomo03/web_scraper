import click
import re
from bs4 import BeautifulSoup
from spellchecker import SpellChecker
from urllib.parse import urljoin, urlparse
import asyncio
import aiohttp

def count_words_from_html(html: str) -> int:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    words = re.findall(r"\b\w+\b", text.lower())
    spell = SpellChecker()
    valid_words = [word for word in words if word in spell]
    return len(valid_words)

# --- Synchrone crawl ---
def sync_crawl(url, visited, max_depth, depth=0):
    if depth > max_depth or url in visited:
        return 0
    visited.add(url)

    try:
        import requests
        response = requests.get(url)
        response.raise_for_status()
        total = count_words_from_html(response.text)

        for link in BeautifulSoup(response.text, "html.parser").find_all("a"):
            href = link.get("href")
            if href:
                absolute_url = urljoin(url, href)
                if urlparse(absolute_url).scheme in ("http", "https"):
                    total += sync_crawl(absolute_url, visited, max_depth, depth=depth + 1)

        return total

    except requests.RequestException:
        return 0

# --- Asynchrone crawl ---
async def async_crawl(url, visited, max_depth, depth=0):
    if depth > max_depth or url in visited:
        return 0

    visited.add(url)

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                html = await response.text()

        total = count_words_from_html(html)

        soup = BeautifulSoup(html, "html.parser")

        tasks = []

        for link in soup.find_all("a"):
            href = link.get("href")
            if href:
                absolute_url = urljoin(url, href)

                if urlparse(absolute_url).scheme in ("http", "https"):
                    # maak coroutine maar start nog niet
                    tasks.append(
                        async_crawl(
                            absolute_url,
                            visited,
                            max_depth,
                            depth=depth + 1
                        )
                    )

        # --- alles tegelijk uitvoeren ---
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # optellen van alle resultaten
        for r in results:
            if isinstance(r, int):
                total += r

        return total

    except Exception:
        return 0
# --- CLI ---
@click.command()
@click.argument('url')
@click.option('--depth', default=1, help="Maximale zoekdiepte")
@click.option('--mode', type=click.Choice(['sync', 'async']), default='sync',
              help="Kies 'sync' voor synchrone of 'async' voor asynchrone uitvoering")
def fetch(url, depth, mode):
    visited = set()

    if mode == 'sync':
        total_words = sync_crawl(url, visited, max_depth=depth)
    elif mode == 'async':
        total_words = asyncio.run(async_crawl(url, visited, max_depth=depth))

    click.echo(f"Totaal aantal woorden over alle pagina's: {total_words}")


if __name__ == '__main__':
    fetch()