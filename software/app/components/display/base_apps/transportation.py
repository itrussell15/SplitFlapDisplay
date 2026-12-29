import datetime
from dataclasses import dataclass
import os
import sys
import requests
from pathlib import Path
from zoneinfo import ZoneInfo
from typing import Callable, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from app.components.core.trigger import IntervalTrigger, PollingTrigger, Trigger
from app.components.core.timing import UpdateFrequency
from app.components.display.display_helper import DisplayHelper
from app.components.display.display_item import (
    DisplayItem,
    DisplayItemType,
    DisplayItemUpdate,
)
import utils

OBA_API_KEY = utils.get_env_var("OBA_API_KEY")


from control.source.display_controller import DisplayInfo

@dataclass
class StopMetadata:
    route_id: int
    stop_name: str
    description: str
    provider: str
    direction: str
    timezone: str

    def __post_init__(self) -> None:
        self.timezone = ZoneInfo(self.timezone)

    @staticmethod
    def from_json(request: Any) -> StopMetadata:
        agency = request["agencies"][0]
        route = request["routes"][0]
        stop = request["stops"][0]
        return StopMetadata(
            route_id=route["id"],
            stop_name=stop["name"],
            description=route["description"],
            provider=agency["name"],
            direction=stop["direction"],
            timezone=agency["timezone"]
        )

@dataclass
class StopEvent:
    arrival_time: float
    departure_time: float
    trip_id: str
    timezone: ZoneInfo

    def __post_init__(self) -> None:
        self.arrival_time = datetime.datetime.fromtimestamp(self.arrival_time)
        self.departure_time = datetime.datetime.fromtimestamp(self.departure_time)

    @staticmethod
    def from_json(request: Any, timezone: ZoneInfo) -> StopEvent:
        return StopEvent(
            arrival_time=request["arrivalTime"] / 1000,
            departure_time=request["departureTime"] / 1000,
            trip_id=request["tripId"],
            timezone=timezone
        )

    @property
    def formatted_arrival_time(self) -> str:
        output = self.arrival_time.strftime("%I:%M%p")
        if output.startswith("0"):
            output = output[1:]
        return output

    @property
    def remaining_min(self) -> int:
        delta = self.arrival_time - datetime.datetime.now()
        return int(delta.total_seconds() // 60)

class StopEvents:

    def __init__(self, events: List[StopEvent]) -> None:
        self.events = events
    
    def __iter__(self) -> None:
        for event in self.events:
            yield event

    def __getitem__(self, index: int) -> StopEvent:
        if isinstance(index, slice):
            start, stop, step = index.indices(len(self.events))
            return [self.events[i] for i in range(start, stop, step)]
        return self.events[index]

    def future(self) -> Optional[StopEvents]:
        now = datetime.datetime.now()
        for i, event in enumerate(self.events):
            delta = event.arrival_time - now
            if delta.days >= 0:
                return self.events[i:]

@dataclass
class StopData:
    current_time: float
    metadata: StopMetadata
    events: StopEvents

    def __post_init__(self) -> None:
        self.current_time = datetime.datetime.fromtimestamp(self.current_time / 1000, tz=self.metadata.timezone)

    @staticmethod
    def from_json(request: Any) -> StopData:
        data = request["data"]
        metadata = StopMetadata.from_json(data["references"])
        stop_events = data["entry"]["stopRouteSchedules"][0]["stopRouteDirectionSchedules"][0]["scheduleStopTimes"]

        stops = []
        for event_data in stop_events:
            event = StopEvent.from_json(
                event_data,
                timezone=metadata.timezone
            )
            stops.append(event)
        return StopData(
            current_time=request["currentTime"],
            metadata=metadata,
            events=StopEvents(stops)
        )

class OneBusAway:

    def __init__(self) -> None:
        self._url = "https://api.pugetsound.onebusaway.org/api/where/{request_type}/{stop_id}.json?key={api_key}"
        
    def get_stop_schedule(self, stop_id: int) -> StopData:
        url = self._url.format(
            request_type="schedule-for-stop",
            stop_id=stop_id,
            api_key=OBA_API_KEY
        )
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            raise ConnectionError()
        
        body = r.json()
        return StopData.from_json(body)


class BusSchedule(DisplayItem):

    description = "Shows bus stop info from One Bus Away"
    app_image = "static/images/bus.png"

    @classmethod
    def trigger_factory(cls, callback: Callable[[], None]) -> Trigger:
        return IntervalTrigger(callback, frequency=UpdateFrequency(seconds=30))

    def __init__(
        self,
        stop_id: int,
        trigger_factory: Optional[Callable[[Callable[[], None]], Trigger]],
    ) -> None:
        super().__init__(
            name="BusApp",
            item_type=DisplayItemType.APP,
            trigger_factory=trigger_factory,
            params=locals(),
        )
        self._stop_id = stop_id
        self._oba = OneBusAway()

    def update(self, display_info: DisplayInfo) -> DisplayItemUpdate:
        helper = DisplayHelper(display_info)
        data = self._oba.get_stop_schedule(self._stop_id)
        flaps = helper.split_and_center(
            data.metadata.stop_name.upper(),
            num_rows=2,
            split_char="&",
            fill_value="WHITE"
        )
        
        next_arrival = data.events.future()[0]
        time = next_arrival.formatted_arrival_time
        if next_arrival.remaining_min > 0:
            is_double_digit = (next_arrival.remaining_min // 10) > 0
            time += "".join([" " for _ in range(2 if is_double_digit else 3)])
            time += f"{next_arrival.remaining_min}M"
        else:
            time += " NOW"
        result = helper.center_row(
            time,
            row_value=3,
            fill_value="WHITE"
        )
        flaps.update(result)
        flaps = helper.default_fill(
            fill_value="WHITE",
            incoming_values=flaps
        )
        return DisplayItemUpdate(flaps=flaps, needs_resolving=True)