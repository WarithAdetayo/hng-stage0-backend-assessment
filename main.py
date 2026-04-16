from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import httpx

app = FastAPI(title="Gender Classification API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GENDERIZE_URL = "https://api.genderize.io"


@app.get("/api/classify")
async def classify(name: str = Query(default=None)):
    # Missing or empty name → 400
    if name is None or name.strip() == "":
        raise HTTPException(
            status_code=400,
            detail={"status": "error", "message": "Missing or empty 'name' query parameter"}
        )

    # Non-string check: FastAPI parses query params as str always,
    # but if someone passes something that can't be a valid name string, reject it.
    # Since FastAPI coerces everything to str, we validate it's a proper string type.
    if not isinstance(name, str):
        raise HTTPException(
            status_code=422,
            detail={"status": "error", "message": "Parameter 'name' must be a string"}
        )

    # Call Genderize API
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(GENDERIZE_URL, params={"name": name})
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=502,
            detail={"status": "error", "message": "Request to Genderize API timed out"}
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail={"status": "error", "message": f"Genderize API returned an error: {e.response.status_code}"}
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "message": "Failed to reach Genderize API"}
        )

    # Edge case: null gender or zero count
    gender = data.get("gender")
    count = data.get("count", 0)

    if gender is None or count == 0:
        return {
            "status": "error",
            "message": "No prediction available for the provided name"
        }

    probability = data.get("probability", 0.0)
    sample_size = count
    is_confident = probability >= 0.7 and sample_size >= 100
    processed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "status": "success",
        "data": {
            "name": data.get("name", name),
            "gender": gender,
            "probability": probability,
            "sample_size": sample_size,
            "is_confident": is_confident,
            "processed_at": processed_at
        }
    }


# Override default 422 validation error format to match required error structure
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"status": "error", "message": "Parameter 'name' must be a string"}
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail}
    )
