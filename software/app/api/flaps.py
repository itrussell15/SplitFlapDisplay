import json
import logging
import time
from dataclasses import asdict
from datetime import datetime
from typing import Any, Dict, List, Tuple

import app.api.common as common
from app.api.dependencies import get_database
from app.api.models.flaps import (
    FlapsByKey,
    FlapsByPosition,
    FlapData,
    FlapUpdateRequest,
    FlapAliasRequest
)
from app.components.core.database_handler import DatabaseError
from fastapi import APIRouter, Depends, HTTPException, Request, status
from utils import get_current_timestamp, TIMESTAMP_FORMAT

from .common import exception_response

router = APIRouter(prefix="/flaps", tags=["Flaps"])
logger = logging.getLogger("DisplayAPI")

@router.get("/valid")
def are_flaps_valid(database=Depends(get_database)):
    return {"valiid": database.flap_positions_initialized()}

@router.get("/", response_model=FlapsByPosition)
def get_flaps(database=Depends(get_database)):
    if not database.flap_positions_initialized():
        exception_response("Flap posiitons not initialized")
    with database.connect() as db:
        flaps = db.get_flaps()
    return flaps

@router.post("/", response_model=FlapData)
def add_flap(request: FlapData, database=Depends(get_database)):
    logger.info(f"Request received to add {(request.key, request.glyph)} at position {request.position}")
    with database.connect() as db:
        row = db.add_flap(request.position, request.key, request.glyph, request.color_hex)
    return row

@router.put("/")
def update_flap(request: FlapUpdateRequest, database=Depends(get_database)):
    if not database.flap_positions_initialized():
        exception_response("Flap posiitons not initialized")
    logger.info(f"Request received to update flap {request.position} to {(request.key, request.glyph)}")

    if len(request.color_hex) != 7 or not request.color_hex.startswith("#"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Color value",
        )

    if len(request.glyph) > 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Displayed data must be a single character",
        )

    logger.info("Searching for existing key")

    # TODO Allow color/display value changes only
    # https://github.com/itrussell15/SplitFlapDisplay/issues/4
    try:
        with database.connect() as db:
            flap_data = db.get_flap_data_by_key(request.key)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Key {request.key} already exists, keys must be unique",
            )
    except DatabaseError:
        # DatabaseErrors are thrown if we get no data to return, so we can ignore it
        pass
    
    with database.connect() as db:
        db.update_flap(
            position=request.position,
            flap_data=FlapData(
                position=request.position,
                key=request.key,
                glyph=request.glyph,
                color_hex=request.color_hex,
                aliases = []
            ),
        )

@router.get("/position/{position}", response_model=FlapData)
def get_flap_data_by_position(position: int, database=Depends(get_database)):
    if not database.flap_positions_initialized():
        exception_response("Flap posiitons not initialized")
    with database.connect() as db:
        flap_data = db.get_flap_data_by_position(position)
    return flap_data

@router.get("/key", response_model=FlapsByKey)
def get_flap_data_by_key(database=Depends(get_database)):
    if not database.flap_positions_initialized():
        exception_response("Flap posiitons not initialized")
    with database.connect() as db:
        map_ = db.get_all_flap_position_by_key()
    return map_

@router.get("/key/{key}", response_model=FlapData)
def get_flap_data_by_key(key: str, database=Depends(get_database)):
    if not database.flap_positions_initialized():
        exception_response("Flap posiitons not initialized")
    with database.connect() as db:
        flap_data = db.get_flap_data_by_key(key)
    return flap_data

@router.post("/alias", response_model=FlapData)
def add_flap_alias(request: FlapAliasRequest, database=Depends(get_database)):
    if not database.flap_positions_initialized():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Flap posiitons not initialized",
        )
    
    with database.connect() as db:
        for fetch_function in [db.get_flap_keys, db.get_flap_glyphs, db.get_flap_aliases]:
            if request.alias in fetch_function():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unable to add alias {request.alias} as this is already in use at position {request.position}",
                )

        db.add_flap_alias(position=request.position, alias=request.alias)
        return db.get_flap_data_by_position(request.position)

@router.delete("/alias", response_model=FlapData)
def remove_flap_alias(request: FlapAliasRequest, database=Depends(get_database)):
    if not database.flap_positions_initialized():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Flap posiitons not initialized",
        )

    with database.connect() as db:
        if request.alias.upper() not in db.get_flap_aliases_by_position(request.position):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{request.alias} not found at position {request.position}",
            )

        db.delete_flap_alias(request.alias.upper())
        flap_data = db.get_flap_data_by_position(request.position)
    
    return flap_data