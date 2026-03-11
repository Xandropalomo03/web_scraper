import click
import requests

# Maak een CLI groep zodat we meerdere commands kunnen toevoegen
@click.group()
def cli():
    pass


# Command dat een URL ophaalt
@click.command()

# Argument dat de gebruiker moet meegeven in de terminal
# Voorbeeld: python main.py fetch https://example.com
@click.argument('url')
def fetch(url):
    try:
        # Stuur een HTTP GET request naar de URL
        response = requests.get(url)

        # Geeft een error als de statuscode geen succes is (bv 404)
        response.raise_for_status()

        # Print de inhoud van de pagina in de terminal
        click.echo(response.text)

    # Vangt fouten op zoals netwerkproblemen of een ongeldige URL
    except requests.RequestException as e:
        click.echo(f"Error fetching URL: {e}")


# Voeg het fetch command toe aan de CLI
cli.add_command(fetch)


# Zorgt dat de CLI alleen start wanneer het script direct wordt uitgevoerd
if __name__ == '__main__':
    cli()