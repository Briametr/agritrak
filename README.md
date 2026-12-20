# AgriTrack — fresh Android-first build

This is a clean starter implementation for the agreed AgriTrack architecture.

## Agreed configuration
- Currency: KES
- Standard wage: fixed daily wage per worker
- Overtime: entered manually and approved by an authorised administrator/accounts officer
- Multiple Android devices and multiple supervisors
- Supervisors are restricted to assigned farm sections
- Offline-first mobile data capture with later synchronisation

## Project layout
- `backend/`: Django REST API, PostgreSQL-ready, SQLite for local development
- `mobile/`: Flutter Android starter with local SQLite queue and sync service
- `docs/`: architecture, payroll, farm-photo and commodity notes

## Important
This is a development starter, not a production deployment. Before real farm/payroll use:
1. Set a strong `DJANGO_SECRET_KEY` and `DEBUG=False`.
2. Configure PostgreSQL, HTTPS, backups and allowed hosts.
3. Configure real authentication/session lifecycle and device security.
4. Test payroll rules, permissions, conflict handling and offline recovery with sample data.
5. Build and test a signed Android App Bundle/APK.
6. Do not store real worker personal data until deployment security has been reviewed.

## Backend quick start (Windows PowerShell)
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Flutter
Install Flutter and Android Studio first, then from `mobile`:
```powershell
flutter create . --platforms=android
flutter pub get
flutter run
```
The `lib/` source is provided. The first run requires Flutter SDK tooling to generate the Android wrapper files.

## API outline
- `POST /api/token/` — obtain JWT access/refresh tokens
- `GET/POST /api/workers/`
- `GET/POST /api/attendance/`
- `GET/POST /api/sales/`
- `GET/POST /api/plans/`
- `GET/POST /api/photos/` — farm-section photographs (multipart upload)
- `GET /api/reports/summary/` — attendance, payroll, sales and planning summary
- `GET /api/planning/advice/` — explainable planning recommendations
- `GET/POST /api/sync/` — submit queued mobile operations

Django admin is at `/admin/`.


## Bulk worker notifications (SMS and WhatsApp)
The backend includes an administrator-only notification campaign endpoint. It can target selected worker IDs, a list of farm section IDs, or all active workers. Workers must have a phone number and explicitly have the relevant `sms_opt_in` or `whatsapp_opt_in` flag enabled. Set those flags only after recording the worker's consent. Phone numbers should use international E.164 format (Kenya examples start with `+254`).

Configure a provider in `backend/.env` (never commit real credentials):
- SMS: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_SMS_FROM`.
- WhatsApp: `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, and optionally `WHATSAPP_API_VERSION`. This uses Meta's WhatsApp Cloud API.

Endpoint: `POST /api/notifications/` with JSON such as:
```json
{
  "channel": "SMS",
  "message": "Work begins at 7:00 AM tomorrow.",
  "section_ids": [1]
}
```
Use `channel: "WHATSAPP"` for WhatsApp, or `worker_ids` to target specific workers. `GET /api/notifications/` lists campaign history; `GET /api/notifications/<id>/` returns per-worker delivery status. The Flutter API helper is `FarmApi.sendBulkNotification(...)`.

Provider setup and compliance are required before live sending. WhatsApp business-initiated messages outside the customer-service window generally require an approved message template; this starter sends text messages and therefore should be used only where the WhatsApp platform permits that message type. Respect opt-outs, local messaging/privacy rules, provider rate limits and costs. Delivery status currently reflects the provider API response, not final handset delivery. Campaign sending is synchronous in this starter and should be moved to a background queue before high-volume production use.
