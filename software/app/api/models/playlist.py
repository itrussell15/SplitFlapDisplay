from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.components.core.timing import UpdateFrequency
from app.components.display.display_item import DisplayItem
from pydantic import BaseModel, Field


class FrequencyModel(BaseModel):
    minutes: int = Field(default=0, ge=0)
    seconds: int = Field(default=0, ge=0, le=59)
    milliseconds: int = Field(default=0, ge=0, le=999)

    def to_update_frequency(self) -> UpdateFrequency:
        return UpdateFrequency(minutes=self.minutes, seconds=self.seconds, milliseconds=self.milliseconds)

    def to_dict(self) -> Dict[str, int]:
        return {"minutes": self.minutes, "seconds": self.seconds, "milliseconds": self.milliseconds}


class AddItemRequest(BaseModel):
    item_type: str
    parameters: Dict[str, Any]


class AddEntryRequest(BaseModel):
    item_type: str
    parameters: Dict[str, Any]
    duration: FrequencyModel


class ItemResponse(BaseModel):
    name: str
    frequency: Optional[FrequencyModel]
    params: Dict[str, Any]


class EntryResponse(BaseModel):
    index: int
    item: ItemResponse
    duration: Optional[FrequencyModel]
    uuid: str


class TimeData(BaseModel):
    start: Optional[float] = None
    end: Optional[float] = None
    remaining: Optional[float] = None
    elapsed: Optional[float] = None


class ActiveEntryResponse(BaseModel):
    entry: EntryResponse
    time_data: Optional[TimeData] = None


class PlaylistResponse(BaseModel):
    current_index: Optional[int] = None
    current_entry: Optional[EntryResponse] = None
    is_active: bool
    entries: List[EntryResponse]


class StatusResponse(BaseModel):
    is_active: bool
    numItems: int
    currentEntry: Optional[EntryResponse] = None
    currentEntryTime: Optional[TimeData] = None
