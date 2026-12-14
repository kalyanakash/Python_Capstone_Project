from database import CountryDatabaseManager
from scraper import scrape_countries


def seed_database(db_path: str = "countries.db", limit: int = 20) -> None:
    """Scrape country records and populate the SQLite database without duplicates."""
    print(f"Scraping the first {limit} countries from the target website...")
    countries = scrape_countries(limit=limit)
    print(f"Scraped {len(countries)} country records.")

    db = CountryDatabaseManager(db_path)
    inserted = db.insert_many_countries(countries)
    skipped = len(countries) - inserted

    all_records = db.get_all_countries()
    print(f"Inserted {inserted} new records into '{db_path}' ({skipped} duplicates skipped).")
    print(f"Total records currently in 'countries' table: {len(all_records)}\n")

    for index, record in enumerate(all_records, start=1):
        print(
            f"{index:2d}. {record['country_name']} | "
            f"Capital: {record['capital']} | "
            f"Population: {record['population']:,} | "
            f"Area: {record['area']} sq. km"
        )


if __name__ == "__main__":
    try:
        seed_database()
    except Exception as exc:
        print(f"Database seeding failed: {exc}")
