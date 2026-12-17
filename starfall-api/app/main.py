from fastapi import FastAPI
from mangum import Mangum
from starfall_engine import __version__ as engine_version

from . import __version__
from .routers import networks, runs, scenarios

app = FastAPI(title="Starfall API", version=__version__)
app.include_router(networks.router)
app.include_router(scenarios.router)
app.include_router(runs.router)


@app.get("/health")
def health():
    return {"status": "ok", "api": __version__, "engine": engine_version}


handler = Mangum(app)  # Lambda entry point
