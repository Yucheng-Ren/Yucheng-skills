import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/stock-radar/scripts"))
import radar


def feed():
    rows = [dict(ticker=f"TEST{i}", price="12.34", change_percentage="-2.5%",
                 volume=str(200-i)) for i in range(20)]
    return dict(last_updated="2026-01-21 16:15:00 US/Eastern",
                **{name: rows for name in radar.BOARDS})


class RadarTests(unittest.TestCase):
    def test_prior_only(self):
        series = {f"2026-01-{i:02}": {"5. volume": "100"} for i in range(1, 21)}
        series["2026-01-21"] = {"5. volume": "999"}
        self.assertEqual(radar.relative_volume(series, "2026-01-21", 200), 2)
        self.assertIsNone(radar.relative_volume(series, "2026-01-20", 200))
        self.assertIsNone(radar.relative_volume(dict.fromkeys(series, {"5. volume": "0"}), "2026-01-21", 200))

    @patch("radar.time.sleep")
    @patch("radar.request")
    def test_budget(self, request, sleep):
        request.side_effect = [feed()] + [{"Time Series (Daily)": {}}] * 20
        self.assertEqual(len(radar.collect(20)["boards"]), 3)
        self.assertEqual(request.call_count, 21)

    @patch("radar.time.sleep")
    @patch("radar.request")
    def test_limit(self, request, sleep):
        request.side_effect = [feed(), ValueError("limit")]
        self.assertTrue(radar.collect(20)["warnings"])
        self.assertEqual(request.call_count, 2)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            radar.parse({"Information": "limit"})
        with self.assertRaises(ValueError):
            radar.render(radar.parse(feed()), {"day": "2025-12-01"}, None)
        with self.assertRaises(ValueError):
            radar.render(radar.parse(feed()), {"day": "2026-01-21",
                         "items": {"TEST0": {"links": ["javascript:alert(1)"]}}}, None)
