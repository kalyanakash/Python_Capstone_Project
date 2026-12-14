import sqlite3
from contextlib import closing


class CountryDatabaseManager:
    """Manages SQLite database operations for the countries table."""

    def __init__(self, db_path: str = "countries.db") -> None:
        self.db_path = db_path
        self.create_table()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create_table(self) -> None:
        query = """
        CREATE TABLE IF NOT EXISTS countries (
            country_name TEXT PRIMARY KEY,
            capital TEXT NOT NULL,
            population INTEGER NOT NULL,
            area REAL NOT NULL
        )
        """
        with closing(self._get_connection()) as conn:
            conn.execute(query)
            conn.commit()

    def insert_country(self, country: dict) -> bool:
        """Insert a single country. Returns True if inserted, False if duplicate."""
        query = """
        INSERT INTO countries (country_name, capital, population, area)
        VALUES (?, ?, ?, ?)
        """
        try:
            with closing(self._get_connection()) as conn:
                conn.execute(
                    query,
                    (
                        country["country_name"],
                        country["capital"],
                        int(country["population"]),
                        float(country["area"]),
                    ),
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def insert_many_countries(self, countries: list[dict]) -> int:
        """Insert multiple countries, skipping duplicates. Returns number inserted."""
        query = """
        INSERT OR IGNORE INTO countries (country_name, capital, population, area)
        VALUES (?, ?, ?, ?)
        """
        inserted_count = 0
        with closing(self._get_connection()) as conn:
            cursor = conn.cursor()
            for country in countries:
                cursor.execute(
                    query,
                    (
                        country["country_name"],
                        country["capital"],
                        int(country["population"]),
                        float(country["area"]),
                    ),
                )
                if cursor.rowcount > 0:
                    inserted_count += 1
            conn.commit()
        return inserted_count

    def get_all_countries(self) -> list[dict]:
        """Retrieve all countries from the database."""
        query = "SELECT country_name, capital, population, area FROM countries"
        with closing(self._get_connection()) as conn:
            rows = conn.execute(query).fetchall()
            return [dict(row) for row in rows]

    def get_country(self, country_name: str) -> dict | None:
        """Retrieve a single country by its natural primary key (country_name)."""
        query = """
        SELECT country_name, capital, population, area
        FROM countries
        WHERE country_name = ?
        """
        with closing(self._get_connection()) as conn:
            row = conn.execute(query, (country_name,)).fetchone()
            return dict(row) if row else None

    def update_country(
        self,
        country_name: str,
        capital: str,
        population: int,
        area: float,
    ) -> bool:
        """Update an existing country's capital, population, and area."""
        query = """
        UPDATE countries
        SET capital = ?, population = ?, area = ?
        WHERE country_name = ?
        """
        with closing(self._get_connection()) as conn:
            cursor = conn.execute(
                query,
                (capital, int(population), float(area), country_name),
            )
            conn.commit()
            return cursor.rowcount > 0

    def delete_country(self, country_name: str) -> bool:
        """Delete a country by its country_name. Returns True if deleted."""
        query = "DELETE FROM countries WHERE country_name = ?"
        with closing(self._get_connection()) as conn:
            cursor = conn.execute(query, (country_name,))
            conn.commit()
            return cursor.rowcount > 0
