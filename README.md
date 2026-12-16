# URL Shortener API
![API docs](docs.png)

A REST API built with Python and FastAPI that converts long URLs into short codes and redirects users to the original link. It also tracks click counts.

## Features
- Create a short link for any valid URL
- Redirect from the short code to the original URL
- Click count and stats for every link
- Invalid URLs return 422
- Duplicate URLs return the existing short code
- Unknown codes return 404

## Tech Stack
Python, FastAPI, SQLAlchemy, SQLite, Pydantic

## Run Locally
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --reload

After starting the server, open `http://127.0.0.1:8000/docs` in your browser.

## Endpoints
- POST /shorten : body {"url": "https://example.com"}, returns a short code
- GET /{code} : redirects to the original URL
- GET /stats/{code} : shows clicks and created time