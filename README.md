# CodeAlpha_UrlShortener
Simple URL Shortener built with Flask and SQLite for backend development

A lightweight RESTful URL Shortener built with **Python (Flask)** and **SQLite** for the CodeAlpha Backend Development Internship.

## Features
- Shortens long `http`/`https` URLs into unique 6-character codes
- Persists URL mappings and click counts in SQLite (`urls.db`)
- Redirects (`302`) short links to their original destinations
- Includes a simple web interface (`GET /`) and click analytics (`GET /stats/<code>`)

## Tech Stack
- **Backend:** Python 3, Flask
- **Database:** SQLite3
- **Frontend:** HTML, CSS, Vanilla JS

## Setup & Run Locally
```bash
git clone [https://github.com/roshanisingh-dev/CodeAlpha_UrlShortener.git](https://github.com/roshanisingh-dev/CodeAlpha_UrlShortener.git)
cd CodeAlpha_UrlShortener
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py