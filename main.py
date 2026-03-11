import click
import requests

@click.group()
def cli():
    pass

@click.command()
@click.argument('url')
def fetch(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        click.echo(response.text)
    except requests.RequestException as e:
        click.echo(f"Error fetching URL: {e}")

cli.add_command(fetch)

if __name__ == '__main__':
    fetch()