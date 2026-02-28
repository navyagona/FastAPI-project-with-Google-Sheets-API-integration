# FastAPI + Google Sheets API Integration

A production-ready REST API built with **FastAPI** that provides full **CRUD operations** on Google Sheets data. Use it as a lightweight data backend powered by Google Sheets.

---

## Features

- ✅ **Read** all rows, or a specific A1-notation range
- ✅ **Append** new rows
- ✅ **Update** existing rows by row number
- ✅ **Delete** rows (with automatic row-shifting)
- ✅ **List** all sheet tabs in the spreadsheet
- ✅ Interactive **Swagger UI** at `/docs`
- ✅ Service Account auth (no browser OAuth needed)
- ✅ Environment-variable driven configuration

---

## Project Structure

```
├── app/
│   ├── core/
│   │   ├── config.py          # Pydantic settings
│   │   └── dependencies.py    # FastAPI DI for SheetsService
│   ├── models/
│   │   └── schemas.py         # Request/Response schemas
│   ├── routers/
│   │   ├── health.py          # GET /health
│   │   └── sheets.py          # CRUD /sheets/*
│   ├── services/
│   │   └── sheets_service.py  # Google Sheets API wrapper
│   └── main.py                # App factory & entry point
├── credentials/               # ← Place your JSON key here (gitignored)
├── .env                       # ← Your environment variables (gitignored)
├── .env.example               # Template for .env
├── requirements.txt
└── README.md
```

---

## Setup Guide

### Step 1 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2 — Create a Google Service Account

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create or select a project
3. Navigate to **APIs & Services → Library** and enable:
   - **Google Sheets API**
4. Go to **APIs & Services → Credentials → Create Credentials → Service Account**
5. Give it any name, click **Done**
6. Open the service account → **Keys tab → Add Key → Create new key → JSON**
7. Download the JSON file

### Step 3 — Place Credentials

Create the `credentials/` folder and put your JSON key there:

```
credentials/
└── service_account.json
```

### Step 4 — Share Your Google Sheet

1. Open your target Google Spreadsheet
2. Click **Share**
3. Add the service account email (found inside the JSON key, `client_email` field)
4. Give it **Editor** access

### Step 5 — Configure Environment

Copy `.env.example` to `.env` and fill in your values:

```bash
copy .env.example .env
```

Edit `.env`:
```env
GOOGLE_CREDENTIALS_FILE=credentials/service_account.json
SPREADSHEET_ID=your_actual_spreadsheet_id_here
```

> **Where to find your Spreadsheet ID:**  
> In the sheet URL: `https://docs.google.com/spreadsheets/d/`**`<SPREADSHEET_ID>`**`/edit`

### Step 6 — Run the API

```bash
uvicorn app.main:app --reload
```

Visit **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)** to use the interactive Swagger UI.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/sheets/tabs` | List all sheet tabs |
| `GET` | `/sheets/{sheet_name}/rows` | Get all rows (header-keyed) |
| `GET` | `/sheets/{sheet_name}/range/{range_}` | Read raw A1 range |
| `POST` | `/sheets/{sheet_name}/rows` | Append a new row |
| `PUT` | `/sheets/{sheet_name}/rows/{row_index}` | Update row by index |
| `DELETE` | `/sheets/{sheet_name}/rows/{row_index}` | Delete row by index |

> **Row indexing:** 1-based. Row 1 = header row, Row 2 = first data row.

---

## Example Requests

### Append a row
```bash
curl -X POST "http://127.0.0.1:8000/sheets/Sheet1/rows" \
  -H "Content-Type: application/json" \
  -d '{"values": ["Alice", "30", "Engineer"]}'
```

### Get all rows
```bash
curl "http://127.0.0.1:8000/sheets/Sheet1/rows"
```

### Update row 2
```bash
curl -X PUT "http://127.0.0.1:8000/sheets/Sheet1/rows/2" \
  -H "Content-Type: application/json" \
  -d '{"values": ["Alice Updated", "31", "Senior Engineer"]}'
```

### Delete row 2
```bash
curl -X DELETE "http://127.0.0.1:8000/sheets/Sheet1/rows/2"
```

---

## Security Notes

- **Never commit** your `credentials/service_account.json` or `.env` files — they are in `.gitignore`
- Restrict service account permissions to only the sheets it needs
- For production, consider adding API key authentication to the FastAPI routes
