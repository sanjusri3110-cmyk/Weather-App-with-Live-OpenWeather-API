"""Weather App with the live OpenWeather API  (single-file version).

Everything is in this one file, so there are no local imports to break.

Setup (once):
    pip install httpx python-dotenv
    Create a file named .env in the SAME folder as this file, containing:
        OPENWEATHER_KEY=your_real_key_here

Run:
    python project-5.py              (interactive, blank line quits)
    python project-5.py London Paris (one-shot)
"""

import os
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

try:
    import httpx
except ImportError:
    sys.exit("Missing package. Run:  pip install httpx python-dotenv")

# ---------------------------------------------------------------- API key
ENV_FILE = Path(__file__).resolve().with_name(".env")  # .env next to this file

try:
    from dotenv import load_dotenv

    load_dotenv(ENV_FILE)
except ImportError:
    # python-dotenv is not installed: read the .env file by hand instead
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                name, _, value = line.partition("=")
                os.environ.setdefault(name.strip(), value.strip().strip("\"'"))

API_KEY = (os.getenv("OPENWEATHER_KEY") or "").strip()

# ---------------------------------------------------------------- settings
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
UNITS = "metric"  # Celsius
TIMEOUT = 10
CACHE_SECONDS = 600  # reuse results for 10 minutes
FORECAST_DAYS = 5

_cache = {}


# ---------------------------------------------------------------- API calls
def api_get(url, city):
    """Return parsed JSON for a city, or None after printing a clear message."""
    key = (url, city.lower())
    cached = _cache.get(key)
    if cached and time.time() - cached[0] < CACHE_SECONDS:
        return cached[1]

    params = {"q": city, "appid": API_KEY, "units": UNITS}
    try:
        response = httpx.get(url, params=params, timeout=TIMEOUT)
    except httpx.TimeoutException:
        print("The request timed out. Please try again.")
        return None
    except httpx.RequestError:
        print("Network problem. Check your internet connection.")
        return None

    if response.status_code == 401:
        print("Invalid API key (401). New keys can take a couple of hours to activate;")
        print("otherwise check OPENWEATHER_KEY in your .env file.")
        return None
    if response.status_code == 404:
        print(f"City '{city}' was not found. Check the spelling (try 'City,CountryCode').")
        return None
    if response.status_code == 429:
        print("Too many requests (429). Wait a minute and try again.")
        return None
    if response.status_code != 200:
        print(f"API error: HTTP {response.status_code}")
        return None

    try:
        data = response.json()
    except ValueError:
        print("The API returned an unreadable reply.")
        return None

    _cache[key] = (time.time(), data)
    return data


# ---------------------------------------------------------------- parsing
def parse_current(data):
    main = data.get("main", {})
    weather = (data.get("weather") or [{}])[0]
    return {
        "city": data.get("name", "Unknown"),
        "country": data.get("sys", {}).get("country", ""),
        "temp": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "humidity": main.get("humidity"),
        "description": weather.get("description", "not available"),
        "wind": data.get("wind", {}).get("speed"),
    }


def parse_forecast(data, days=FORECAST_DAYS):
    """One row per day: the entry closest to midday plus that day's low/high."""
    by_day = defaultdict(list)
    for entry in data.get("list", []):
        stamp = entry.get("dt_txt")
        try:
            when = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            continue
        by_day[when.date()].append((when, entry))

    rows = []
    for day in sorted(by_day)[:days]:
        entries = by_day[day]
        _, entry = min(entries, key=lambda item: abs(item[0].hour - 12))
        temps = [e.get("main", {}).get("temp") for _, e in entries]
        temps = [t for t in temps if t is not None]
        weather = (entry.get("weather") or [{}])[0]
        rows.append(
            {
                "date": day.strftime("%a %d %b"),
                "temp": entry.get("main", {}).get("temp"),
                "low": min(temps) if temps else None,
                "high": max(temps) if temps else None,
                "description": weather.get("description", "not available"),
            }
        )
    return rows


# ---------------------------------------------------------------- display
def fmt(value, suffix="", digits=1):
    return f"{value:.{digits}f}{suffix}" if isinstance(value, (int, float)) else "n/a"


def show_current(info):
    place = f"{info['city']}, {info['country']}" if info["country"] else info["city"]
    print(f"\n=== Weather in {place} ===")
    print(f"Temperature : {fmt(info['temp'], ' C')} (feels like {fmt(info['feels_like'], ' C')})")
    print(f"Humidity    : {fmt(info['humidity'], ' %', 0)}")
    print(f"Wind        : {fmt(info['wind'], ' m/s')}")
    print(f"Conditions  : {info['description'].capitalize()}")


def show_forecast(rows):
    if not rows:
        print("\nNo forecast available.")
        return
    print("\n5-day forecast")
    print(f"{'Date':<11} {'Temp':>8} {'Low/High':>12}  Conditions")
    print("-" * 52)
    for row in rows:
        low_high = f"{fmt(row['low'], digits=0)} / {fmt(row['high'], digits=0)} C"
        print(f"{row['date']:<11} {fmt(row['temp'], ' C'):>8} {low_high:>12}  {row['description'].capitalize()}")


def report(city):
    current = api_get(CURRENT_URL, city)
    if current is None:
        return
    show_current(parse_current(current))
    forecast = api_get(FORECAST_URL, city)
    if forecast is not None:
        show_forecast(parse_forecast(forecast))


# ---------------------------------------------------------------- main
def main():
    if not API_KEY or API_KEY == "your_key_here":
        print("No API key found.")
        print(f"Create this file: {ENV_FILE}")
        print("and put this line in it:  OPENWEATHER_KEY=your_real_key_here")
        sys.exit(1)

    cities = [c.strip() for c in sys.argv[1:] if c.strip()]
    if cities:
        for city in cities:
            report(city)
        return

    print("Weather App (press Enter on an empty line to quit)")
    while True:
        city = input("\nCity: ").strip()
        if not city:
            print("Goodbye!")
            break
        report(city)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
