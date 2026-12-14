# Aadukalam Sports Arena — JRBA Full-Stack Project

A Flask + SQLite court-booking application based on the JRBA Section 2 practical assessment. It uses Python, SQLite, Flask and plain HTML/CSS/JavaScript. Node.js is needed only if you want to run the JavaScript tests; npm packages are not required.

## Open and run in VS Code (Windows)

1. Download and extract the ZIP file.
2. Open VS Code → **File → Open Folder** → choose the extracted `aadukalam-sports-arena` folder.
3. Open **Terminal → New Terminal**. Make sure the terminal is inside the project folder.
4. Check Python is installed: `py --version` (Python 3.10 or newer).
5. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

6. Install the packages (you can run these without activating the environment):

   ```powershell
   .venv\Scripts\python.exe -m pip install --upgrade pip
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

7. Start the website:

   ```powershell
   .venv\Scripts\python.exe app.py
   ```

8. Open **http://127.0.0.1:5000** in Chrome. Keep the VS Code terminal open while using the website. Press `Ctrl+C` in the terminal to stop it.

### If you prefer activating the environment

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, run this once in that terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Demo accounts

- Staff: `nandhini@aadukalam.in` / `Staff@2026`
- Customer: `arun@example.com` / `Arun@2026`

## Features

- Customer registration, login and logout with hashed passwords and Flask sessions.
- Active court listing and date-based hourly availability.
- Server-side price quote calculation and booking creation.
- Prevents overlapping bookings.
- Customers can view and cancel their own bookings; staff can view all bookings for a date.
- Responsive booking page and JSON REST API.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Environment name |
| `SECRET_KEY` | `dev-only-secret` | Flask session signing key; set a unique secret in production |
| `DATABASE_PATH` | `arena.db` | SQLite database file path |

The app creates `arena.db` from `schema.sql` and `seed.sql` when the database file does not exist. Do not commit the database or a real `.env` file.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health and environment |
| GET | `/api/courts` | Active courts; optional sport filter |
| GET | `/api/courts/<id>` | One active court |
| GET | `/api/courts/<id>/slots?date=YYYY-MM-DD` | Hourly availability |
| POST | `/api/auth/register` | Register customer |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Current user |
| GET | `/api/quote` | Public price quote |
| POST | `/api/bookings` | Create booking (login required) |
| GET | `/api/bookings/mine` | Current user's bookings |
| POST | `/api/bookings/<id>/cancel` | Cancel own booking or staff cancellation |
| GET | `/api/admin/bookings?date=YYYY-MM-DD` | Staff daily booking list |

## Run tests

Python tests (after installing requirements):

```powershell
.venv\Scripts\python.exe -m pytest -q
```

JavaScript helper tests (optional; requires Node.js 20+):

```powershell
node --test tests/quote.test.js
```

## Deploy (Render)

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Set `APP_ENV=production` and a long, unique `SECRET_KEY` in the host dashboard.
- Add your live URL to this README after deployment.

Note: free hosting with an ephemeral filesystem may reset SQLite data on restart. Use persistent storage for durable bookings.

## Assessment reminder

Use this as a learning starter, run the tests yourself, inspect the API in the browser's Network tab, make your own Git commits, and maintain your own honest AI Usage Log and report as required by the assessment. Be prepared to explain the code you submit.
