import os
import sys
from pathlib import Path
import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.context import lifespan
from app.api.base import API_VERSION
from app.api import (
    apps,
    base,
    display,
    do_not_disturb,
    flaps,
    module,
    playlist,
    static_items
)
from app.frontend import frontend
from utils import create_logger


create_logger(level=logging.DEBUG)
logger = logging.getLogger(__name__)
app = FastAPI(lifespan=lifespan)

base_dir = os.path.join(os.getcwd(), "app")

modules_with_routers = [
    apps,
    base,
    display,
    do_not_disturb,
    flaps,
    module,
    playlist,
    static_items
]


app.include_router(frontend.router)
for module in modules_with_routers:
    logger.info(f"Adding {module.__name__} router")
    app.include_router(module.router, prefix=f"/api/{API_VERSION}")

app.mount("/static", StaticFiles(directory=os.path.join(base_dir, "frontend", "static")), name="static")
app.mount("/", StaticFiles(directory=os.path.join(base_dir, "frontend"), html=True), name="frontend")