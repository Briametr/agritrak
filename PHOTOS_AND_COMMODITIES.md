# Farm photographs and editable commodity names

## Farm photographs
- A `FarmPhoto` record belongs to one `FarmSection`.
- Each photo has an optional caption, capture timestamp, uploader and stored image file.
- API endpoint: `POST /api/photos/` (multipart fields: `section`, `image`, optional `caption`).
- API endpoint: `GET /api/photos/` lists photos visible to the signed-in user.
- Non-admin users only see photos belonging to their assigned sections.
- Local development media is served by Django only while `DEBUG=True`. Production must use secure object storage or a properly configured media server, with authenticated access.

## Commodity names
- Commodity records are managed through the existing CRUD endpoint `/api/commodities/`.
- `POST /api/commodities/` creates a commodity.
- `PATCH /api/commodities/<id>/` renames or updates an existing commodity.
- Existing sales retain their link to the commodity record when its display name changes.
- The Flutter `FarmApi.saveCommodity` helper supports both creating and renaming.

## Mobile integration note
The Flutter source now includes an image picker dependency and authenticated multipart upload helper. A signed-in UI must pass the current JWT token and selected farm-section ID. For reliable offline photo capture, store the selected image in app-private storage and add its path and metadata to a durable upload queue; upload it after connectivity returns. That queue/UI is a follow-on integration task and is not claimed as complete in this starter.
