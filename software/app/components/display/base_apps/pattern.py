import datetime
import os
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from app.components.core.trigger import IntervalTrigger, PollingTrigger, Trigger
from app.components.core.updater import UpdateFrequency
from app.components.display.display_helper import DisplayHelper
from app.components.display.display_item import (
    DisplayItem,
    DisplayItemType,
    DisplayItemUpdate,
)
from control.source.display_controller import DisplayInfo


class PatternApp(DisplayItem):

    description = "Pattern Generator"
    app_image = "static/images/clock-icon.png"

    @classmethod
    def trigger_factory(cls, callback: Callable[[], None]) -> Trigger:
        return IntervalTrigger(callback, frequency=UpdateFrequency(seconds=10))

    def __init__(
        self,
        trigger_factory: Optional[Callable[[Callable[[], None]], Trigger]],
    ) -> None:
        super().__init__(
            name="PatternApp",
            item_type=DisplayItemType.APP,
            trigger_factory=trigger_factory,
            params=locals(),
        )
        self._current_values = None
        self._odd = False

    def _fill(self, row: int, columns: int, fill_value: int, fill_odd: bool) -> Dict[Tuple[int, int], int]:
        output = {}
        for col in range(1, columns + 1):
            odd_value = col % 2 == 1
            if fill_odd and odd_value:
                self.logger.info(f"Filling {(row, col)}")
                output[(row, col)] = fill_value
            if not fill_odd and not odd_value:
                self.logger.info(f"Filling {(row, col)}")
                output[(row, col)] = fill_value
        return output
            
    def update(self, display_info: DisplayInfo) -> DisplayItemUpdate:
        helper = DisplayHelper(display_info)
        flaps = {}
        row1 = self._fill(
            1,
            display_info.columns,
            fill_value=display_info.num_flaps-1,
            fill_odd=self._odd
        )
        row2 = self._fill(
            2,
            display_info.columns,
            fill_value=display_info.num_flaps-1,
            fill_odd=not self._odd
        )
        row3 = self._fill(
            3,
            display_info.columns,
            fill_value=display_info.num_flaps-1,
            fill_odd=self._odd
        )
        flaps.update(row1)
        flaps.update(row2)
        flaps.update(row3)

        self._odd = not self._odd
        flaps = helper.default_fill(fill_value=0, incoming_values=flaps)
        return DisplayItemUpdate(flaps=flaps, needs_resolving=False)
