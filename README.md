# Astro App

A Flask web app for real-time astrological data. Shows today's planetary positions and generates personal natal charts from birth details.

## Features

- **Today's Sky** — live planetary positions with zodiac sign, description, and moon phase
- **Birth Chart** — enter your birth date, time, and city to generate a full 10-planet natal chart
- **Planet cards** — Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Stack

- Python / Flask
- Kerykeion (astrological calculations)
- Pandas + OpenPyXL (zodiac and transit data)
