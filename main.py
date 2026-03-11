import click
import requests
import re
from bs4 import BeautifulSoup

# Command dat een URL ophaalt
@click.command()
@click.argument('url')
def fetch(url):
    try:
        # Stuur een HTTP GET request naar de URL
        response = requests.get(url)
        response.raise_for_status()

        # Parse de HTML
        soup = BeautifulSoup(response.text, "html.parser")

        # Haal alleen de tekst uit de pagina (zonder HTML tags)
        text = soup.get_text()

        # Zoek alle woorden met woordgrenzen
        words = re.findall(r"\b\w+\b", text)

        # Print alle gevonden woorden
        for word in words:
            click.echo(word)

    except requests.RequestException as e:
        click.echo(f"Error fetching URL: {e}")

if __name__ == '__main__':
    fetch()