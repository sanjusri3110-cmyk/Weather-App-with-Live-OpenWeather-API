# Weather App with Live OpenWeather API

A command-line Python app that fetches real-time weather from the [OpenWeather](https://openweathermap.org/api) API. For any city it shows the temperature, humidity, wind speed and conditions, plus a 5-day forecast table.

Built for InternCircle Python Programming, Project 05.

## Features

- Current temperature (°C), feels-like temperature, humidity, wind speed and description
- 5-day forecast: one row per day with the midday temperature, the day's low/high and the conditions
- Handles unknown cities (404), a bad or inactive API key (401), rate limits (429), other API errors, timeouts and network problems with clear messages
- Missing fields in the reply never crash the program (`.get()` with safe defaults)
- Results are cached for 10 minutes so repeated lookups do not use up the free request limit
- The API key is kept in a `.env` file that is never committed to Git

## Requirements

- Python 3.10 or newer
- A free OpenWeather API key
- `httpx` and `python-dotenv`

## Setup

### 1. Get an API key

1. Create a free account at [openweathermap.org](https://openweathermap.org/api).
2. Open **My API keys** in your account and copy your key.
3. New keys can take up to a couple of hours to start working. A 401 error right after sign-up usually just means you need to wait.

### 2. Install

```bash
git clone <your-repository-link>
cd weather-app
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Add your key

Copy the template and put your key in it:

```bash
# Windows:  copy .env.example .env
# macOS/Linux:  cp .env.example .env
```

Then edit `.env`:

```
OPENWEATHER_KEY=paste_your_real_key_here
```

## Run

Interactive mode (press Enter on an empty line to quit):

```bash
python weather_app.py
```

One-shot mode for one or more cities:

```bash
python weather_app.py London
python weather_app.py Mumbai Tokyo "New York"
```

Tip: add a country code for common city names, for example `Paris,FR`.

## Example output

The layout looks like this (values depend on the live weather):

```
=== Weather in London, GB ===
Temperature : 12.3 °C (feels like 11.0 °C)
Humidity    : 80 %
Wind        : 4.1 m/s
Conditions  : Light rain

5-day forecast
Date            Temp       Low/High  Conditions
----------------------------------------------------
Tue 01 Dec   15.0 °C      9 / 15 °C  Light rain
...
```

Add your own screenshot of a real result to a `screenshots/` folder.

## How I protect the API key

- The key is stored only in `.env`, which is listed in `.gitignore`, so Git never tracks it.
- The code reads it with `os.getenv("OPENWEATHER_KEY")` after `load_dotenv()`. It never appears in the source code.
- `.env.example` contains only a placeholder, so the repository shows what is needed without exposing a real key.
- Before every push, `git status` should not list `.env`.
- If a key is ever leaked, delete it in the OpenWeather account and create a new one.

## Error handling

| Situation | What the app does |
|---|---|
| City not found (404) | Tells you to check the spelling |
| Invalid or inactive key (401) | Explains that new keys take time to activate |
| Too many requests (429) | Asks you to wait and try again |
| Timeout or no internet | Prints a clear message and keeps running |
| Missing key in `.env` | Shows setup instructions and exits |

## Tests

The tests mock the network, so they run offline and need no API key:

```bash
python -m unittest discover -s tests -v
```

They cover a successful lookup, unknown city, bad key, rate limit, server error, network error, timeout, caching, missing fields and forecast grouping.

## Project structure

```
weather-app/
├── weather_app.py        # the app
├── tests/
│   └── test_weather_app.py
├── requirements.txt
├── .env.example          # template (no real key)
├── .gitignore            # keeps .env out of Git
└── README.md
```

## API endpoints used

- Current weather: `https://api.openweathermap.org/data/2.5/weather`
- 5-day / 3-hour forecast: `https://api.openweathermap.org/data/2.5/forecast`
