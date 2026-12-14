# End-to-End Country Data Pipeline & Analytics System

A complete Python capstone project that scrapes real country data from the web, stores the first 20 countries in an SQLite database using Object-Oriented Programming, exposes CRUD operations through a FastAPI REST API, retrieves the data using a standalone Python client into a Pandas DataFrame, exports the dataset to CSV, and generates a Matplotlib scatter plot.

---

## Pipeline Overview

```text
Target Website (https://www.scrapethissite.com/pages/simple/)
   │
   ▼
Web Scraper (scraper.py — Requests + BeautifulSoup)
   │  Extracts the first 20 countries in original webpage order
   ▼
SQLite Database (database.py + seed.py → countries.db)
   │  OOP CountryDatabaseManager with natural primary key (country_name)
   ▼
REST API Server (main.py — FastAPI + Uvicorn + Pydantic)
   │  5 CRUD endpoints + interactive Swagger UI at /docs
   ▼
Python Client (client.py — Requests + Pandas + Matplotlib)
   │
   ├──► exported_countries.csv   (Clean CSV without DataFrame index)
   └──► population_vs_area.png   (Scatter plot: Population vs Area)
```

---

## Technologies Used

| Technology | Purpose |
| --- | --- |
| **Requests** | Sends HTTP requests to scrape the website and call the FastAPI server |
| **BeautifulSoup (`beautifulsoup4`)** | Parses webpage HTML and extracts country fields using CSS selectors |
| **SQLite (`sqlite3`)** | Built-in relational database storing country records in `countries.db` |
| **FastAPI** | Builds the REST API and auto-generates Swagger UI documentation |
| **Uvicorn** | ASGI web server that runs the FastAPI application locally |
| **Pydantic** | Validates API request payloads and enforces data types |
| **Pandas** | Converts JSON API responses into a DataFrame and exports to CSV |
| **Matplotlib** | Generates and saves the Population vs Area scatter plot PNG |

---

## Project Structure

```text
Capstone Project/
├── venv/                    # Python virtual environment
├── scraper.py               # Scrapes the first 20 countries from the target website
├── database.py              # CountryDatabaseManager OOP class for SQLite CRUD operations
├── seed.py                  # Connects scraper.py to database.py to populate countries.db
├── main.py                  # FastAPI REST API with 5 CRUD endpoints
├── client.py                # Standalone client: fetches API data, exports CSV, saves plot
├── countries.db             # Generated SQLite database (20 country records)
├── exported_countries.csv   # Generated CSV export from API data
├── population_vs_area.png   # Generated Matplotlib scatter plot
├── requirements.txt         # External Python dependencies
├── .gitignore               # Excludes venv/ and Python cache files from Git
└── README.md                # Project documentation and instructions
```

> **Note on `.gitignore`:** The `.gitignore` file excludes `venv/`, `__pycache__/`, and `*.pyc` from Git so that machine-specific virtual environments and bytecode caches are not committed to the repository. Anyone cloning this repository should create their own virtual environment using the setup steps below.

---

## Setup Instructions

### 1. Create and Activate the Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Step-by-Step Execution Instructions

### Step 1: Test the Web Scraper (Optional Standalone Check)

```bash
python scraper.py
```

- Scrapes `https://www.scrapethissite.com/pages/simple/`.
- Extracts **only the first 20 countries** in original webpage order (`Andorra` through `Belgium`).
- Converts `population` to `int` and `area` to `float` (including scientific notation such as Antarctica's `1.4E7` → `14000000.0`).
- Preserves missing capitals (such as Antarctica) as `"None"`.

### Step 2: Populate the SQLite Database (`countries.db`)

```bash
python seed.py
```

- Initializes `countries.db` with the `countries` table.
- Inserts the 20 scraped records.
- Safe to run multiple times — duplicate records are skipped automatically (`0` inserted, `20` skipped on re-run).

### Step 3: Start the FastAPI Server (Terminal 1)

```bash
uvicorn main:app --reload
```

- Server starts at `http://127.0.0.1:8000`.
- Open interactive **Swagger UI** in your browser at:
  - **http://127.0.0.1:8000/docs**
- Note: Opening `http://127.0.0.1:8000/` directly returns `404 Not Found` because the API endpoints live under `/countries` and docs live at `/docs`.

### Step 4: Run the Client Application (Terminal 2)

Keep **Terminal 1** running, open a **second terminal**, activate `venv`, and run:

```bash
python client.py
```

- Sends `GET http://127.0.0.1:8000/countries`.
- Loads the JSON response into a Pandas DataFrame and prints all 20 rows in the terminal.
- Exports `exported_countries.csv` (4 columns, no index column).
- Saves `population_vs_area.png` (scatter plot with title `Population vs Area of Countries`, X-axis `Population`, Y-axis `Area (sq. km)`, and gridlines).

### Step 5: Stop the Server

When finished, press `Ctrl + C` in **Terminal 1** to stop Uvicorn.

---

## Database Schema (`countries.db`)

Table: **`countries`** (uses `country_name` as a natural primary key — no auto-increment ID column).

| Column | SQLite Type | Constraint |
| --- | --- | --- |
| `country_name` | `TEXT` | `PRIMARY KEY` |
| `capital` | `TEXT` | `NOT NULL` |
| `population` | `INTEGER` | `NOT NULL` |
| `area` | `REAL` | `NOT NULL` |

---

## REST API Endpoints (`main.py`)

| Method | Endpoint | Success Status | Error Statuses | Description |
| --- | --- | --- | --- | --- |
| `GET` | `/countries` | `200 OK` | `500` | Retrieve all stored countries |
| `GET` | `/countries/{country_name}` | `200 OK` | `404`, `500` | Retrieve one country by name |
| `POST` | `/countries` | `201 Created` | `409`, `422`, `500` | Create a new country record |
| `PUT` | `/countries/{country_name}` | `200 OK` | `404`, `422`, `500` | Update an existing country's capital, population, and area |
| `DELETE` | `/countries/{country_name}` | `200 OK` | `404`, `500` | Delete an existing country record |

### Testing All 5 Endpoints in Swagger UI (`http://127.0.0.1:8000/docs`)

1. **`GET /countries`** → Returns `200 OK` with all 20 countries.
2. **`GET /countries/{country_name}`** → Enter `Andorra` → Returns `200 OK`:
   ```json
   {
     "country_name": "Andorra",
     "capital": "Andorra la Vella",
     "population": 84000,
     "area": 468.0
   }
   ```
3. **`POST /countries`** → Send:
   ```json
   {
     "country_name": "Testland",
     "capital": "Test City",
     "population": 100000,
     "area": 500.5
   }
   ```
   Returns `201 Created` (sending the same payload again returns `409 Conflict`).
4. **`PUT /countries/{country_name}`** → Enter `Testland` and send:
   ```json
   {
     "capital": "Updated City",
     "population": 150000,
     "area": 600.0
   }
   ```
   Returns `200 OK` with the updated record.
5. **`DELETE /countries/{country_name}`** → Enter `Testland` → Returns `200 OK`:
   ```json
   {
     "message": "Country 'Testland' deleted successfully."
   }
   ```
   (Deleting it again returns `404 Not Found`.)

---

## Verification Checklist

- [x] `python scraper.py` scrapes exactly 20 countries (`Andorra` → `Belgium`) with `int` population and `float` area.
- [x] `python seed.py` creates `countries.db` with `country_name` as primary key, inserts 20 rows, and skips duplicates on re-run.
- [x] `uvicorn main:app --reload` serves all 5 CRUD endpoints and Swagger UI at `http://127.0.0.1:8000/docs`.
- [x] `python client.py` retrieves JSON from the running API, prints the 20-row DataFrame, exports `exported_countries.csv` without an index column, and saves `population_vs_area.png`.

---

## Data Source Attribution

Country data is scraped from [Countries of the World: A Simple Example](https://www.scrapethissite.com/pages/simple/), which attributes its dataset to [http://peric.github.io/GetCountries/](http://peric.github.io/GetCountries/).

