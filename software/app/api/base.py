import logging
from fastapi import APIRouter, Request

API_VERSION = "v1"
RELEASE_VERSION = "1.0"

router = APIRouter()

logger = logging.getLogger("BaseAPI")
logger.info("Started")

@router.get("/health")
async def health_check(request: Request):
    return {"status": "online"}

@router.get("/version")
async def release_version(request: Request):
    return {"version": RELEASE_VERSION}