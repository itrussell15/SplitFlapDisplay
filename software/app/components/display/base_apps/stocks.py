import os
import datetime
import enum
import sys
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import requests

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from app.components.core.trigger import IntervalTrigger, Trigger
from app.components.core.timing import UpdateFrequency
from app.components.display.display_item import (
    DisplayItem,
    DisplayItemType,
    DisplayItemUpdate,
)
from app.components.display.display_helper import DisplayHelper
from control.source.display_controller import DisplayInfo
from utils import ApiKeyError

API_KEY_NAME: str = "FINNHUB_API_KEY"
REQUEST_URL = "https://finnhub.io/api/v1/quote?symbol={TICKER}&token={API_KEY}"

@dataclass
class StockData:
    current_price: float
    change: float
    percent_change: float 
    daily_high: float
    daily_low: float
    daily_open: float
    previous_close: float


class StockApp(DisplayItem):

    description = "Display data about current stock information"
    app_image = "static/images/stock_chart.png"

    @classmethod
    def trigger_factory(cls, callback: Callable[[], None]) -> Trigger:
        return IntervalTrigger(callback, frequency=UpdateFrequency(seconds=2))

    def __init__(
        self,
        trigger_factory: Optional[Callable[[Callable[[], None]], Trigger]],
        ticker: str,
    ) -> None:
        super().__init__(
            name="StockApp",
            item_type=DisplayItemType.APP,
            trigger_factory=trigger_factory,
            params=locals(),
        )
        self._api_key = os.getenv(API_KEY_NAME, None)
        if self._api_key is None:
            raise ApiKeyError(API_KEY_NAME)
        
        self.ticker = ticker

    def fetch_ticker_info(self, ticker: str) -> StockData:
        request_url = REQUEST_URL.format(TICKER=self.ticker, API_KEY=self._api_key)
        print(request_url)

        r = requests.get(request_url)
        if r.status_code != 200:
            raise ConnectionError()

        data = r.json()
        return StockData(
            current_price=data["c"],
            change=data["d"],
            percent_change=data["dp"],
            daily_high=data["h"],
            daily_low=data["l"],
            daily_open=data["o"],
            previous_close=data["pc"]
        )


    def update(self, display_info: DisplayInfo) -> DisplayItemUpdate:
        helper = DisplayHelper(display_info)
        ticker_info = self.fetch_ticker_info(self.ticker)

        is_same = ticker_info.percent_change == 0.0

        row1 = self.ticker
        row2 = f"${ticker_info.current_price}"

        if not is_same:
            went_up = ticker_info.percent_change > 0
            percent_change_text = f"{ticker_info.percent_change:.2f}%"
            price_change_text = str(ticker_info.change)
            if not went_up:
                direction_char = "↓"
                percent_change_text = percent_change_text[1:]
                price_change_text = price_change_text[1:]
            else:
                direction_char = "↑"

            price_change_text = f"{"-" if not went_up else ""}${price_change_text}"
            percent_change_text = f"{direction_char}{percent_change_text}"
        row3 = f"{price_change_text} {percent_change_text}"
        
        flaps = helper.center_rows([row1, row2, row3])
        return DisplayItemUpdate(
            flaps=flaps,
            needs_resolving=True
        )
