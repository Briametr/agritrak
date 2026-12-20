# Offline and multi-device design

The mobile app uses a local SQLite queue. Each offline operation must carry a stable client-generated UUID. When connectivity returns, the app pushes queued operations to `/api/sync/push/`. The backend uses unique device record IDs and worker/date uniqueness to help prevent duplicate attendance.

Production hardening still required:
- Persist the same `device_record_id` from client payloads (the starter currently uses server defaults; extend serializer/model handling before enabling real offline writes).
- Add pull sync with per-record updated timestamps / change cursors.
- Define conflict resolution for edits (server version, client version, and explicit conflict state).
- Encrypt sensitive local data and secure token storage.
- Retry with exponential backoff and expose sync errors to users.
- Enforce section-level access on every write, not only list visibility.
