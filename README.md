# AI Kisan Core

Multi-crop disease diagnosis and weather-driven crop risk advisory platform for Indian agriculture.

The repository contains:
- A **FastAPI backend** (`main.py`, v3.3) with:
  - **AI crop disease diagnosis** (`POST /predict`) using the Google Gemini API (`google-genai`) with trilingual output (English, Telugu, Hindi).
  - **Weather-aware crop risk advisories** (`GET /weather-advisory`) powered by [Open-Meteo](https://open-meteo.com/) and IP geolocation via [ip-api.com](http://ip-api.com/).
- A **Next.js frontend** (`crop-ai-frontend/`) that currently surfaces the real-time weather advisory UI.
- **Legacy local paddy vision assets** at the repository root (`paddy_model.pth`, `test_check.py`, `write_main.py`, `setup_paddy.py`, `t2.jpg`) from an earlier PyTorch MobileNetV3-Large prototype.

---

## Repository Structure

```text
kisan-ai-core/
├── main.py                         # Active FastAPI app (v3.3): Gemini diagnosis + weather advisory
├── requirements.txt                # Python dependencies for the active backend
├── schemas/
│   ├── __init__.py
│   └── weather.py                  # Pydantic models for /weather-advisory responses
├── services/
│   ├── __init__.py
│   └── weather_service.py          # IP geolocation, Open-Meteo fetch, rule-based crop advisories
├── paddy_model.pth                 # Legacy MobileNetV3-Large paddy checkpoint (~16.3 MiB)
├── t2.jpg                          # Sample image used by test_check.py
├── test_check.py                   # Standalone local inference script for paddy_model.pth
├── write_main.py                   # Legacy script that overwrites main.py with a PyTorch paddy API
├── setup_paddy.py                  # Incomplete imports stub (references transformers)
└── crop-ai-frontend/               # Next.js 16 + React 19 + Tailwind CSS v4 frontend
    ├── app/
    │   ├── globals.css
    │   ├── layout.js
    │   ├── page.js                 # Renders WeatherAdvisory
    │   └── favicon.ico
    ├── components/
    │   ├── WeatherAdvisory.tsx     # GPS / IP / manual lat-lon weather advisory UI
    │   └── listcomprehension.py    # Unrelated 7-line Python scratch snippet
    ├── public/                     # Default Next.js SVG assets
    ├── package.json
    ├── package-lock.json
    ├── jsconfig.json
    ├── next.config.mjs
    ├── postcss.config.mjs
    ├── AGENTS.md
    ├── CLAUDE.md
    └── README.md                   # Default create-next-app README
```

---

## Prerequisites

- **Python** 3.10+ (for the `tuple[...]` / `list[...]` type hints in `services/weather_service.py`)
- **Node.js** & **npm** (for `crop-ai-frontend/`)
- A **Google Gemini API key** (`GEMINI_API_KEY`) for `POST /predict` (not required for `GET /weather-advisory`)

---

## Setup & Running Locally

### 1. Backend (FastAPI)

```bash
python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file in the repository root (already listed in `.gitignore`):

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Start the API server on port `8000` (the URL expected by the frontend):

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Interactive OpenAPI docs are available at `http://127.0.0.1:8000/docs`.

### 2. Frontend (Next.js)

```bash
cd crop-ai-frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The UI calls `http://127.0.0.1:8000/weather-advisory` directly and supports:
- **Device GPS** (`navigator.geolocation`) with automatic fallback to IP geolocation.
- **Manual latitude / longitude** input.

---

## API Reference

### `GET /`

Returns service status and version.

```json
{
  "status": "online",
  "engine": "AI Kisan Pan-India Multi-Crop Diagnostic & Weather System",
  "version": "3.3"
}
```

### `POST /predict`

Accepts a multipart image upload (`file`) and returns a structured trilingual diagnosis (`CropDiagnosticResponse`) generated via Gemini (`temperature=0.1`).

- Falls back sequentially across `gemini-2.5-flash` -> `gemini-2.0-flash` -> `gemini-1.5-flash` (up to 2 attempts per model on `503`/`UNAVAILABLE`/`429` or transient errors).
- Returns `500` if `GEMINI_API_KEY` is missing, `400` if the uploaded file is empty, and `503` if all fallback attempts fail.
- Response includes `success`, `is_plant_or_crop`, `crop_identified_{en,te,hi}`, `diagnosis_{en,te,hi}`, `confidence_score`, `certainty_level` (`HIGH` / `MEDIUM` / `LOW`), `visual_symptoms`, `treatment` (`chemical_spray_{en,te,hi}` and `organic_solution_{en,te,hi}`), and `ranked_possibilities`.

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -F "file=@t2.jpg;type=image/jpeg"
```

### `GET /weather-advisory`

Fetches current microclimate data (`temperature_2m`, `relative_humidity_2m`, `precipitation`, `wind_speed_10m`) from Open-Meteo and returns rule-based crop risk advisories.

- Optional query parameters: `lat` (float), `lon` (float).
- When `lat` or `lon` is omitted, looks up coordinates via `http://ip-api.com/json/{client_ip}` (or `http://ip-api.com/json/` for `127.0.0.1`), falling back to `13.6288, 79.4192` (`Andhra Pradesh (Default)`).
- Advisory rules (`services/weather_service.py`):
  - `humidity >= 75%` or `precipitation > 0 mm` -> **HIGH** risk advisories for Paddy (Blast, Bacterial Leaf Blight) and Chilli (Anthracnose Fruit Rot).
  - `temperature > 30°C` and `humidity < 60%` -> **HIGH** risk advisory for Cotton (Thrips, Whiteflies, Mites).
  - Otherwise -> **LOW** risk general advisory.

```bash
curl "http://127.0.0.1:8000/weather-advisory?lat=13.6288&lon=79.4192"
```

---

## Legacy Paddy Vision Prototype

The root directory still holds files from an earlier local MobileNetV3-Large paddy-only pipeline:

- `paddy_model.pth` — PyTorch checkpoint (~16.3 MiB) expecting `classes` and `model_state`.
- `test_check.py` — Loads `paddy_model.pth` and prints the top-3 predictions for `t2.jpg`.
- `write_main.py` — Older generator script for a 10-class paddy-only API (`POST /api/v1/predict/leaf`, v8.0.0). **Do not run `write_main.py` unless you intend to overwrite the current Gemini-based `main.py`.**
- `setup_paddy.py` — Unused 5-line imports stub referencing `transformers`.

> Note: `torch`, `torchvision`, and `transformers` are **not** listed in `requirements.txt`. Install them separately if running `test_check.py`.

---

## Known Notes & Limitations

- **Language mismatch on `/weather-advisory`:** The docstring in `main.py` mentions Telugu, Hindi, and English, but `schemas/weather.py` and `services/weather_service.py` return `advisory_en` and `advisory_te` only (no Hindi field).
- **Partial frontend integration:** `crop-ai-frontend/` currently wires up `GET /weather-advisory` against a hardcoded `http://127.0.0.1:8000` URL and does not yet include an image-upload UI for `POST /predict`.
- **Frontend configuration:** `crop-ai-frontend/components/WeatherAdvisory.tsx` is TypeScript, while `package.json` does not explicitly declare `typescript` and only `jsconfig.json` is committed. `app/layout.js` and `crop-ai-frontend/README.md` still contain default `create-next-app` content.
- **Unrelated file:** `crop-ai-frontend/components/listcomprehension.py` is a 7-line Python scratch snippet.
- **Hardening for production:** `main.py` enables CORS with `allow_origins=["*"]` and `allow_credentials=True`, `/predict` does not strictly validate file size or image MIME types, and `services/weather_service.py` calls `ip-api.com` over plain HTTP.
- **Dependencies:** `requirements.txt` pins `gunicorn` (for production WSGI/ASGI serving), `pillow` (used by `test_check.py`), and `requests` (unused by the active FastAPI code).
