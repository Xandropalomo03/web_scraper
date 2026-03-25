import click
import requests
import re
from bs4 import BeautifulSoup
from spellchecker import SpellChecker
from urllib.parse import urljoin, urlparse

# makkelijk later te vervangen door CLI argument
MAX_DEPTH = 1

def crawl(url, visited, depth, max_depth):
    if depth > max_depth:
        return 0

    if url in visited:
        return 0

    visited.add(url)

    try:
        response = requests.get(url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # --- WOORDEN ---
        text = soup.get_text()
        words = re.findall(r"\b\w+\b", text.lower())

        spell = SpellChecker()
        valid_words = [word for word in words if word in spell]

        total = len(valid_words)

        # --- LINKS RECURSIEF ---
        for link in soup.find_all("a"):
            href = link.get("href")
            if href:
                absolute_url = urljoin(url, href)

                if urlparse(absolute_url).scheme in ("http", "https"):
                    total += crawl(absolute_url, visited, depth + 1, max_depth)

        return total

    except requests.RequestException:
        return 0


@click.command()
@click.argument('url')
def fetch(url):
    visited = set()

    total_words = crawl(url, visited, 0, MAX_DEPTH)

    click.echo(f"Totaal aantal woorden over alle pagina's: {total_words}")


if __name__ == '__main__':
    fetch()