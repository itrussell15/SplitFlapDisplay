import sys
import datetime
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent.parent))

from control.source.display_controller import DisplayInfo
from app.components.display.base_apps.transportation import OneBusAway


class TestOneBusAway(unittest.TestCase):
    def setUp(self):
        self.oba = OneBusAway()
        self.info = DisplayInfo(rows=3, columns=15, num_flaps=64, modules=[])

    def test_api_call(self):
        data = self.oba.get_stop_schedule(10950)
        now = datetime.datetime.now()
        # for event in data.events:
        #     delta = event.arrival_time - now
        #     print(f"Time: {event.arrival_time} Delta: {delta.days}")
        #     if delta.days > 0:
        #         break
        # print(f"Latest: {event}")
        print(data.events.future()[0])

if __name__ == "__main__":
    unittest.main()
