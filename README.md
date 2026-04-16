# Gender Classification API

A FastAPI service that wraps the [Genderize.io](https://genderize.io) API with data processing and validation.

## Endpoint

### `GET /api/classify?name=<name>`

Classifies the gender of a given name.

**Example request:**
```
GET /api/classify?name=James
```

**Example response:**
```json
{
  "status": "success",
  "data": {
    "name": "James",
    "gender": "male",
    "probability": 0.99,
    "sample_size": 1234,
    "is_confident": true,
    "processed_at": "2026-04-01T12:00:00Z"
  }
}
```

## Error Responses

| Scenario | Status Code | Response |
|---|---|---|
| Missing/empty `name` | 400 | `{"status": "error", "message": "..."}` |
| Invalid type | 422 | `{"status": "error", "message": "..."}` |
| No prediction available | 200 | `{"status": "error", "message": "No prediction available for the provided name"}` |
| Genderize API failure | 502 | `{"status": "error", "message": "..."}` |

## Processing Rules

- `sample_size` = `count` from Genderize API (renamed)
- `is_confident` = `true` only when **both**: `probability >= 0.7` AND `sample_size >= 100`
- `processed_at` = current UTC time in ISO 8601 format, generated on every request

## Running Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

API will be available at `http://localhost:8000`

## Deployment

### Railway (recommended)
1. Push this repo to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Railway auto-detects the `Procfile` and deploys

### Render
1. Push to GitHub
2. Go to [render.com](https://render.com) → New Web Service → connect repo
3. Set **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Set **Environment**: Python 3

### Fly.io
```bash
fly launch
fly deploy
```

## CORS

All origins are allowed (`Access-Control-Allow-Origin: *`).
