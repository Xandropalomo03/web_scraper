import click
import requests
import re
from bs4 import BeautifulSoup
from collections import Counter
from spellchecker import SpellChecker

@click.command()
@click.argument('url')
def fetch(url):
    try:
        response = requests.get(url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # --- TEKST EN WOORDEN ---
        text = soup.get_text()
        words = re.findall(r"\b\w+\b", text.lower())

        spell = SpellChecker()
        valid_words = [word for word in words if word in spell]

        word_counts = Counter(valid_words)

        click.echo("Woordfrequenties:\n")
        for word, count in word_counts.most_common():
            click.echo(f"{word}: {count}")

        # --- LINKS ---
        click.echo("\nLinks op de pagina:\n")

        links = soup.find_all("a")

        for link in links:
            href = link.get("href")
            if href:  # alleen als er effectief een link is
                click.echo(href)

    except requests.RequestException as e:
        click.echo(f"Error fetching URL: {e}")

if __name__ == '__main__':
    fetch()