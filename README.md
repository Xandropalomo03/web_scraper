<h1 align="center">web_scraper</h1>

<p align="center">
  Een command-line crawler die vanaf één URL recursief links volgt en het totaal aantal geldige woorden over alle bezochte pagina's telt.
  <br />
  Synchroon met <code>requests</code> of asynchroon met <code>aiohttp</code>, te kiezen met één optie.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12-blue.svg" alt="Python 3.12" />
</p>

---

## Waarom web_scraper

Wie wil weten hoeveel tekst er op een website staat, moet normaal gezien pagina per pagina openen,
de links volgen en zelf bijhouden wat al bekeken is. Bovendien telt een naïeve telling ook losse
tekens, codefragmenten en andere rommel uit de HTML mee.

`web_scraper` doet dat in één commando: het haalt de pagina op, haalt de zichtbare tekst uit de
HTML, houdt alleen woorden over die de spellchecker kent, en volgt daarna de links tot een
opgegeven diepte. Elke URL wordt maar één keer bezocht. Dezelfde crawl kan synchroon of asynchroon
draaien, zodat je beide aanpakken naast elkaar kunt vergelijken.

Het project is gemaakt als schooloefening: stap voor stap van een eenvoudige synchrone scraper naar
een recursieve crawler met een asynchrone variant.

## Functionaliteit

Alles staat in `main.py`.

| Onderdeel | Functie | Wat het doet |
|---|---|---|
| Woordtelling | `count_words_from_html` | Parset de HTML met BeautifulSoup, haalt de tekst eruit, splitst die met de regex `\b\w+\b` (in kleine letters) en telt alleen woorden die `pyspellchecker` kent |
| Links ophalen | `extract_links` | Zoekt alle `<a href>`-links, maakt ze absoluut met `urljoin` en houdt alleen `http`- en `https`-links over |
| Synchrone crawler | `sync_crawl` | Haalt pagina's één voor één op met `requests` (timeout 5 s) en volgt de links recursief |
| Asynchrone crawler | `async_crawl` | Haalt pagina's op met `aiohttp` (timeout 10 s) en bezoekt de links van een pagina tegelijk via `asyncio.gather` |
| Foutmelding | `report_failure` | Schrijft een overgeslagen pagina met de reden naar stderr |
| CLI | `fetch` | Click-commando met het argument `URL` en de opties `--depth` en `--mode` |

Foutafhandeling: een HTTP-status van 400 of hoger, een timeout of een netwerkfout levert voor die
pagina 0 woorden op; de crawl loopt verder met de rest. Elke overgeslagen pagina wordt via
`report_failure` op stderr gemeld, zodat je ziet welke pagina's niet meegeteld zijn.

## Hoe het werkt

```mermaid
graph TB
    person(["Gebruiker<br/>Draait het commando in de terminal"])
    site[("Website<br/>Start-URL en gelinkte pagina's")]

    subgraph systeem ["web_scraper (main.py)"]
        direction TB
        cli["fetch<br/>Click-CLI: URL, --depth, --mode"]
        sync["sync_crawl<br/>requests, één pagina tegelijk"]
        async["async_crawl<br/>aiohttp + asyncio.gather"]
        count["count_words_from_html<br/>BeautifulSoup + pyspellchecker"]
        links["extract_links<br/>absolute http/https-links"]
    end

    person -->|start| cli
    cli -->|--mode sync| sync
    cli -->|--mode async| async
    sync -->|GET| site
    async -->|GET| site
    sync --> count
    sync --> links
    async --> count
    async --> links
    links -.->|volgende diepte| sync
    links -.->|volgende diepte| async

    classDef person fill:#08427b,color:#fff,stroke:#052e56
    classDef container fill:#438dd5,color:#fff,stroke:#2d6ca8
    classDef external fill:#7f8c8d,color:#fff,stroke:#606b6d

    class person person
    class cli,sync,async,count,links container
    class site external
```

1. `fetch` maakt een lege set `visited` en start de gekozen crawler op diepte 0.
2. De crawler stopt als de diepte groter is dan `--depth` of als de URL al in `visited` staat.
   Anders markeert hij de URL als bezocht en haalt hij de pagina op.
3. Van de HTML telt `count_words_from_html` de geldige woorden en geeft `extract_links` de links terug.
4. Elke link wordt met diepte + 1 opnieuw gecrawld; de woordaantallen worden opgeteld.
5. `fetch` toont het totaal.

Met `--depth 0` wordt alleen de start-URL geteld, met de standaardwaarde `--depth 1` ook alle pagina's
waar die direct naar linkt.

## Tech stack

| Laag | Technologie |
|---|---|
| Taal | Python 3.12 |
| CLI | Click |
| HTTP (synchroon) | requests |
| HTTP (asynchroon) | aiohttp, asyncio |
| HTML-parsing | BeautifulSoup 4 (`html.parser`) |
| Woordfilter | pyspellchecker |

De exacte versies staan vastgepind in `requirements.txt`.

## Gebruiken

```bash
git clone https://github.com/Xandropalomo03/web_scraper
cd web_scraper
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
```

Daarna:

```bash
# Synchroon, standaarddiepte 1
python main.py https://example.com

# Asynchroon, twee niveaus diep
python main.py https://example.com --depth 2 --mode async

# Alle opties
python main.py --help
```

Het resultaat is één regel op stdout:

```text
Totaal aantal woorden over alle pagina's: <aantal>
```

Pagina's die mislukken verschijnen op stderr, bijvoorbeeld:

```text
Overgeslagen: https://example.com/bestaat-niet (HTTP 404)
```

| Optie | Standaard | Betekenis |
|---|---|---|
| `URL` | (verplicht) | De pagina waar de crawl begint |
| `--depth` | `1` | Maximale zoekdiepte; `0` = alleen de start-URL |
| `--mode` | `sync` | `sync` of `async` |

## Tests

Er zijn geen tests.

## Bekende beperkingen

- De crawler blijft niet binnen het domein van de start-URL: elke `http`/`https`-link wordt gevolgd,
  ook naar andere websites. Het aantal pagina's kan daardoor snel oplopen bij een hogere `--depth`.
- `robots.txt` wordt niet gelezen en er is geen vertraging tussen verzoeken.
- De asynchrone modus opent een nieuwe `aiohttp.ClientSession` per pagina en start alle links van een
  pagina tegelijk, zonder limiet op het aantal gelijktijdige verzoeken.
- `SpellChecker()` gebruikt de standaardtaal van `pyspellchecker` (Engels); Nederlandse woorden worden
  dus grotendeels niet meegeteld.
- De timeouts verschillen per modus: 5 s synchroon, 10 s asynchroon.
