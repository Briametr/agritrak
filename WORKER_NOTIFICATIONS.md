# Worker bulk notifications

Administrators can send SMS or WhatsApp notifications to all active workers, selected farm sections, or selected worker IDs. The backend checks channel-specific opt-in flags and requires a saved phone number. A campaign and per-worker delivery record are retained for auditing.

## Worker consent
- Record permission before setting `sms_opt_in` or `whatsapp_opt_in` to true.
- Honour opt-outs promptly by setting the relevant flag to false.
- Store phone numbers in international E.164 format, e.g. `+2547XXXXXXXX`.

## Provider setup
Copy `.env.example` to `.env` and configure either Twilio SMS credentials or Meta WhatsApp Cloud API credentials. Keep all secrets on the backend; never put them in the Flutter app.

## API
`POST /api/notifications/` accepts `channel` (`SMS` or `WHATSAPP`), `message`, and optional `worker_ids` or `section_ids`. If neither target list is provided, all active opted-in workers are selected. Only the ADMIN role can create campaigns. `GET /api/notifications/` lists campaigns and `GET /api/notifications/<id>/` returns delivery records.

WhatsApp template and 24-hour customer-service-window rules apply. The current integration sends text messages only and does not implement approved template messages or inbound replies. Delivery status means the provider accepted the request; it is not proof that the worker's handset received or read it.
