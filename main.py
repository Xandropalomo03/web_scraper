import click
import re
from bs4 import BeautifulSoup
from spellchecker import SpellChecker
from urllib.parse import urljoin, urlparse
import asyncio
import aiohttp

# FUNCTIE: TEL WOORDEN IN HTML
def count_words_from_html(html: str) -> int:
    # Parse HTML naar een BeautifulSoup object
    soup = BeautifulSoup(html, "html.parser")

    # Haal alle zichtbare tekst uit de pagina
    text = soup.get_text()

    # Zoek alle woorden (letters en cijfers) met regex
    words = re.findall(r"\b\w+\b", text.lower())

    # Gebruik spellchecker om enkel geldige woorden te behouden
    spell = SpellChecker()
    valid_words = [word for word in words if word in spell]

    # Return totaal aantal geldige woorden
    return len(valid_words)

# FUNCTIE: EXTRAHEER LINKS UIT HTML
def extract_links(html: str, base_url: str):
    # Parse HTML
    soup = BeautifulSoup(html, "html.parser")
    links = []

    # Zoek alle <a> tags (links)
    for link in soup.find_all("a"):
        href = link.get("href")

        if href:
            # Zet relatieve links om naar absolute URLs
            absolute_url = urljoin(base_url, href)

            # Filter enkel HTTP/HTTPS links
            if urlparse(absolute_url).scheme in ("http", "https"):
                links.append(absolute_url)

    return links

# FUNCTIE: MELD EEN OVERGESLAGEN PAGINA OP STDERR (zodat de telling op stdout zuiver blijft)
def report_failure(url, reason):
    click.echo(f"Overgeslagen: {url} ({reason})", err=True)

# SYNCHRONE CRAWLER
def sync_crawl(url, visited, max_depth, depth=0):
    # Stop als we te diep gaan of URL al bezocht is
    if depth > max_depth or url in visited:
        return 0

    # Markeer URL als bezocht
    visited.add(url)

    try:
        import requests

        # Haal pagina op met timeout
        response = requests.get(url, timeout=5)

        # Stop bij HTTP fouten (bv. 404, 500)
        if response.status_code >= 400:
            report_failure(url, f"HTTP {response.status_code}")
            return 0

        # Gooi exception bij HTTP errors
        response.raise_for_status()

        html = response.text

        # Tel woorden op deze pagina
        total = count_words_from_html(html)

        # Haal alle links uit de pagina
        links = extract_links(html, url)

        # Recursief alle links bezoeken
        for link in links:
            total += sync_crawl(link, visited, max_depth, depth=depth + 1)

        return total

    # Vang alle netwerkfouten op (timeout, DNS, etc.)
    except requests.RequestException as e:
        report_failure(url, type(e).__name__)
        return 0

# ASYNCHRONE CRAWLER
async def async_crawl(url, visited, max_depth, depth=0):
    # Stop als we te diep gaan of URL al bezocht is
    if depth > max_depth or url in visited:
        return 0

    # Markeer URL als bezocht
    visited.add(url)

    try:
        # Stel timeout in voor requests
        timeout = aiohttp.ClientTimeout(total=10)

        # Maak een HTTP sessie
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:

                # Stop bij HTTP fouten
                if response.status >= 400:
                    report_failure(url, f"HTTP {response.status}")
                    return 0

                # Lees HTML van de pagina
                html = await response.text()

        # Tel woorden op deze pagina
        total = count_words_from_html(html)

        # Haal alle links uit de pagina
        links = extract_links(html, url)

        # Maak een lijst van async taken (recursieve calls)
        tasks = [
            async_crawl(link, visited, max_depth, depth=depth + 1)
            for link in links
        ]

        # Voer alle taken tegelijk uit (parallel)
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Tel resultaten op; onverwachte fouten melden in plaats van stil negeren
        for link, r in zip(links, results):
            if isinstance(r, int):
                total += r
            else:
                report_failure(link, type(r).__name__)

        return total

    # Vang async netwerkfouten op
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        report_failure(url, type(e).__name__)
        return 0

# CLI
@click.command()
@click.argument('url')
@click.option('--depth', default=1, help="Maximale zoekdiepte")
@click.option('--mode', type=click.Choice(['sync', 'async']), default='sync',
              help="Kies tussen synchrone en asynchrone uitvoering")
def fetch(url, depth, mode):
    # Set om bij te houden welke URLs al bezocht zijn
    visited = set()

    # Kies modus
    if mode == 'sync':
        total_words = sync_crawl(url, visited, max_depth=depth)
    else:
        total_words = asyncio.run(async_crawl(url, visited, max_depth=depth))

    # Toon resultaat
    click.echo(f"Totaal aantal woorden over alle pagina's: {total_words}")

# ENTRY POINT
if __name__ == '__main__':
    fetch()