# Room AQI Monitor

A self-hosted indoor air quality monitor running on a Raspberry Pi 5. Reads particulate matter, CO₂, temperature, and humidity from two Sensirion sensors, stores time-series data in SQLite via Django, and serves a live dashboard with historical analysis.

## Hardware

| Component | Role | I²C Address |
|---|---|---|
| Raspberry Pi 5 Model B | Host | — |
| Sensirion SPS30 | PM1.0 / PM2.5 / PM4.0 / PM10 | 0x69 |
| Sensirion SCD41 | CO₂ / Temperature / Humidity | 0x62 |

## Features

- **Live dashboard** — current readings updated every ~5 seconds
- **Multi-standard AQI** — India (CPCB), USA (EPA 2024), China (HJ 633-2012), computed per reading
- **Storage** — raw readings → 2-minute averages → hourly averages → daily high/low records
- **Historical analysis** — filterable charts for any date range via a JSON API endpoint
- **System overview** — Pi hardware stats (CPU, memory, temperature, uptime)

## Data Flow

```
sensors.py (polling loop, every 5 s)
  └── SensorReading          raw reading written to DB
  └── TwoMinuteAverages      rolling 2-minute average (every 24 raw readings)

process_daily_data.py
  └── HourlyAverages         hourly aggregates from TwoMinuteAverages
  └── HighLowData            daily high/low summary
  └── deletes raw SensorReadings older than yesterday
```

## Web Routes

| Path | Description |
|---|---|
| `/` or `/dashboard/` | Live readings dashboard |
| `/analysis/` | Historical charts |
| `/analysis/data/` | JSON API (date-range query) |
| `/system/` | Pi system overview |

## Project Structure

```
room_aqi/
├── aqi_calculator.py       AQI breakpoint logic for IN / US / CN standards
├── sensors.py              Sensor polling loop; writes to Django ORM
├── process_daily_data.py   Nightly aggregation and archival script
├── sensor/
│   ├── models.py           SensorReading, TwoMinuteAverages, HourlyAverages, HighLowData
│   ├── views.py            Dashboard, analysis, and API views
│   ├── urls.py             URL routing
│   └── templates/sensor/   base.html, index.html, analysis.html, system_overview.html
└── requirements.txt
```

## Setup

**Dependencies**

```bash
pip install -r requirements.txt
```

`requirements.txt` covers Django 6, Gunicorn, and the Sensirion I²C driver stack for SPS30 and SCD41.

**Database**

```bash
python manage.py migrate
```

**Run the sensor loop**

```bash
python sensors.py
```

The loop warms up for 60 seconds, then writes a `SensorReading` every ~5 seconds and a `TwoMinuteAverages` record every ~2 minutes.

**Run the web server**

```bash
gunicorn room_aqi.wsgi
```

**Systemd services** — recommended for running the sensor loop and web server on boot and keep running in case of unprecedented system restart. Create services for *sensors.py* and *process_daily_data.py*.

## AQI Standards

AQI is calculated independently for PM2.5 and PM10 under each standard; the reported value is `max(sub-index_PM2.5, sub-index_PM10)`.

| Standard | PM2.5 range | PM10 range |
|---|---|---|
| India CPCB | 0–1000 µg/m³ (6 bands) | 0–1000 µg/m³ (6 bands) |
| USA EPA 2024 | 0–325.4 µg/m³ (6 bands) | 0–604 µg/m³ (7 bands) |
| China HJ 633-2012 | 0–500 µg/m³ (7 bands) | 0–600 µg/m³ (7 bands) |
