from fastapi import FastAPI

app = FastAPI(title="Taskora API", version="0.1.0")


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    """Report process availability without checking the database."""
    return {"status": "ok"}
