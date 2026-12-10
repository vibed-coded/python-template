"""Application package."""


def main() -> None:
    """Run the API server (entry point for `uv run app`)."""
    import uvicorn

    uvicorn.run("app.main:create_app", factory=True, host="0.0.0.0", port=8000)
