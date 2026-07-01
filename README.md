# OCR Dashboard

Personal tool for tracking purchases: scan product labels (OCR), save products, generate invoice PDFs, sync purchase emails, and fetch Amazon price history via Keepa.

## Features

- **OCR preview** — upload a photo, review extracted serial/name/UPC before saving
- **Products & invoices** — create invoices with auto-generated PDFs
- **Email sync** — pull messages from IMAP inbox and mark them processed
- **Price history** — fetch and cache Amazon prices via Keepa API
- **Auth** — JWT login, all business endpoints protected

## Requirements

- Python 3.11+
- Node.js 18+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed and on PATH
- Optional: Keepa API key, IMAP mailbox credentials

### Windows: install Tesseract

Download from https://github.com/UB-Mannheim/tesseract/wiki and add install folder to PATH.

## Backend setup

```powershell
cd c:\Users\zseba\Desktop\mm
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

- Set `SECRET_KEY` to a long random string
- Add `KEEPA_API_KEY` if you want price history
- Add `IMAP_*` settings if you want email sync

Create a user:

```powershell
python scripts\create_user.py --email you@example.com --password yourpassword
```

Or register via the web UI.

Start API:

```powershell
python run.py
```

API docs: http://127.0.0.1:8000/docs

## Frontend setup

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Typical workflow

1. **OCR / Products** — upload label photo, fix fields, add ASIN if known, save product
2. **Invoices** — select product, enter price/date, generate PDF
3. **Emails** — click "Sync mailbox", mark purchase confirmations as processed
4. **Price history** — search by product name or ASIN to compare current vs historical price

## Project layout

```
mm/
  app/              FastAPI backend
  frontend/         React + Ant Design UI
  templates/        Invoice HTML template
  storage/pdfs/     Generated PDF files
  scripts/          CLI utilities
```

## Notes

- SQLite is fine for single-user local use. For multiple users or remote access, switch `DATABASE_URL` to PostgreSQL.
- Keepa requires a valid API key and ASIN (10 chars, starts with B).
- Gmail IMAP requires an app password if 2FA is enabled.
