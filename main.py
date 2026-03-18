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
        text = soup.get_text()

        words = re.findall(r"\b\w+\b", text.lower())

        # PySpellChecker initialiseren (Engels standaard)
        spell = SpellChecker()

        # Optioneel: filter alleen "bekende" woorden
        valid_words = [word for word in words if word in spell]

        # Tel woorden
        word_counts = Counter(valid_words)

        # Print de Counter
        for word, count in word_counts.most_common():
            click.echo(f"{word}: {count}")

    except requests.RequestException as e:
        click.echo(f"Error fetching URL: {e}")

if __name__ == '__main__':
    fetch()