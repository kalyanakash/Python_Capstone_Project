import sqlite3

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from database import CountryDatabaseManager

app = FastAPI(
    title="Country Data Pipeline API",
    description="REST API for managing scraped country records stored in SQLite.",
    version="1.0.0",
)

db = CountryDatabaseManager("countries.db")


class CountryBase(BaseModel):
    capital: str = Field(..., min_length=1, description="Capital city name")
    population: int = Field(..., ge=0, description="Population count")
    area: float = Field(..., ge=0.0, description="Area in square kilometers")


class CountryCreate(CountryBase):
    country_name: str = Field(..., min_length=1, description="Unique country name")


class CountryUpdate(CountryBase):
    pass


class CountryResponse(CountryCreate):
    pass


@app.get("/countries", response_model=list[CountryResponse], status_code=status.HTTP_200_OK)
def get_all_countries():
    try:
        return db.get_all_countries()
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        ) from exc


@app.get(
    "/countries/{country_name}",
    response_model=CountryResponse,
    status_code=status.HTTP_200_OK,
)
def get_country(country_name: str):
    try:
        country = db.get_country(country_name)
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        ) from exc

    if country is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' not found.",
        )
    return country


@app.post(
    "/countries",
    response_model=CountryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_country(country: CountryCreate):
    record = country.model_dump()
    try:
        inserted = db.insert_country(record)
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        ) from exc

    if not inserted:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Country '{country.country_name}' already exists.",
        )
    return record


@app.put(
    "/countries/{country_name}",
    response_model=CountryResponse,
    status_code=status.HTTP_200_OK,
)
def update_country(country_name: str, country: CountryUpdate):
    try:
        updated = db.update_country(
            country_name=country_name,
            capital=country.capital,
            population=country.population,
            area=country.area,
        )
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        ) from exc

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' not found.",
        )

    return {
        "country_name": country_name,
        "capital": country.capital,
        "population": country.population,
        "area": country.area,
    }


@app.delete("/countries/{country_name}", status_code=status.HTTP_200_OK)
def delete_country(country_name: str):
    try:
        deleted = db.delete_country(country_name)
    except sqlite3.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {exc}",
        ) from exc

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' not found.",
        )

    return {"message": f"Country '{country_name}' deleted successfully."}
