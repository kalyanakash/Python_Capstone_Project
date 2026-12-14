import requests
from bs4 import BeautifulSoup

TARGET_URL = "https://www.scrapethissite.com/pages/simple/"


def parse_population(raw_value: str) -> int:
    cleaned = raw_value.strip().replace(",", "")
    if not cleaned:
        raise ValueError("Missing population value.")
    return int(float(cleaned))


def parse_area(raw_value: str) -> float:
    cleaned = raw_value.strip().replace(",", "")
    if not cleaned:
        raise ValueError("Missing area value.")
    return float(cleaned)


def scrape_countries(limit: int = 20, url: str = TARGET_URL) -> list[dict]:
    """Scrape the first `limit` countries from the target webpage in original order."""
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch webpage '{url}': {exc}") from exc

    soup = BeautifulSoup(response.text, "html.parser")
    country_blocks = soup.select("div.country")

    if not country_blocks:
        raise RuntimeError("No country records found on the webpage.")

    countries = []
    for block in country_blocks[:limit]:
        name_el = block.select_one("h3.country-name")
        capital_el = block.select_one("span.country-capital")
        population_el = block.select_one("span.country-population")
        area_el = block.select_one("span.country-area")

        if not name_el or not population_el or not area_el:
            raise ValueError("Encountered a country block with missing required HTML elements.")

        country_name = name_el.get_text(strip=True)
        if not country_name:
            raise ValueError("Encountered a country record with an empty country name.")

        raw_capital = capital_el.get_text(strip=True) if capital_el else ""
        capital = raw_capital if raw_capital else "None"

        try:
            population = parse_population(population_el.get_text(strip=True))
            area = parse_area(area_el.get_text(strip=True))
        except ValueError as exc:
            raise ValueError(
                f"Failed to parse numeric fields for '{country_name}': {exc}"
            ) from exc

        countries.append(
            {
                "country_name": country_name,
                "capital": capital,
                "population": population,
                "area": area,
            }
        )

    return countries


if __name__ == "__main__":
    try:
        scraped_countries = scrape_countries(limit=20)
        print(f"Successfully scraped {len(scraped_countries)} countries:\n")
        for index, country in enumerate(scraped_countries, start=1):
            print(
                f"{index:2d}. {country['country_name']} | "
                f"Capital: {country['capital']} | "
                f"Population: {country['population']:,} | "
                f"Area: {country['area']} sq. km"
            )
    except Exception as exc:
        print(f"Scraping error: {exc}")
