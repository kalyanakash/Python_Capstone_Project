import matplotlib
import pandas as pd
import requests

matplotlib.use("Agg")
import matplotlib.pyplot as plt

API_URL = "http://127.0.0.1:8000/countries"
CSV_OUTPUT = "exported_countries.csv"
PLOT_OUTPUT = "population_vs_area.png"
REQUIRED_COLUMNS = ["country_name", "capital", "population", "area"]


def fetch_countries(api_url: str = API_URL) -> list[dict]:
    """Retrieve all country records from the running FastAPI service."""
    try:
        response = requests.get(api_url, timeout=15)
        response.raise_for_status()
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            f"Could not connect to FastAPI server at '{api_url}'. "
            "Make sure the server is running with: uvicorn main:app --reload"
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"API request failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError("API did not return valid JSON.") from exc

    if not isinstance(data, list) or len(data) == 0:
        raise RuntimeError("API returned an empty country list. Seed the database first.")

    return data


def build_dataframe(records: list[dict]) -> pd.DataFrame:
    """Convert JSON records into a Pandas DataFrame with the four expected columns."""
    df = pd.DataFrame(records)
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing expected columns in API response: {missing_cols}")
    return df[REQUIRED_COLUMNS]


def export_to_csv(df: pd.DataFrame, filename: str = CSV_OUTPUT) -> None:
    """Export the DataFrame to a CSV file without the DataFrame index."""
    try:
        df.to_csv(filename, index=False, encoding="utf-8")
    except OSError as exc:
        raise RuntimeError(f"Failed to export CSV file '{filename}': {exc}") from exc


def generate_scatter_plot(df: pd.DataFrame, filename: str = PLOT_OUTPUT) -> None:
    """Generate and save a scatter plot of Population vs Area."""
    try:
        plt.figure(figsize=(10, 6))
        plt.scatter(
            df["population"],
            df["area"],
            color="steelblue",
            edgecolor="black",
            alpha=0.8,
        )
        plt.title("Population vs Area of Countries")
        plt.xlabel("Population")
        plt.ylabel("Area (sq. km)")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()
    except Exception as exc:
        raise RuntimeError(f"Failed to generate scatter plot '{filename}': {exc}") from exc


def main() -> None:
    print(f"Fetching country data from {API_URL}...")
    records = fetch_countries(API_URL)

    df = build_dataframe(records)

    print("\nRetrieved Country Data:")
    print(df.to_string(index=False))

    export_to_csv(df, CSV_OUTPUT)
    print(f"\nExported {len(df)} records to '{CSV_OUTPUT}'.")

    generate_scatter_plot(df, PLOT_OUTPUT)
    print(f"Saved scatter plot to '{PLOT_OUTPUT}'.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Client error: {exc}")
