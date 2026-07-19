from __future__ import annotations

from fastapi import FastAPI

from .state import LatestResult


def create_api(latest: LatestResult) -> FastAPI:
    app = FastAPI(title="StickFight AI", docs_url="/docs")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": latest.get().status}

    @app.get("/latest")
    def get_latest() -> dict:
        return latest.get().as_dict()

    return app

