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

    def test_numeric_sort_and_missing_last(self):
        from sorting import ordered
        rows = [{"volume": n} for n in (None, 20, 100, 0)]
        for descending, expected in [(True, [100, 20, 0, None]), (False, [0, 20, 100, None])]:
            result = ordered(rows, "volume", descending)
            self.assertEqual([r["volume"] for r in result], expected)

    def test_preview_has_volume_default_and_all_sort_directions(self):
        from tempfile import TemporaryDirectory
        report = radar.parse(feed())
        report["boards"]["most_actively_traded"].reverse()
        with TemporaryDirectory() as folder:
            output = Path(folder) / "report.html"
            radar.render(report, {}, output)
            preview = output.read_text(encoding="utf-8").split("<script>")[0]
        self.assertLess(preview.index(">TEST0<"), preview.index(">TEST19<"))
        self.assertIn('aria-label="成交股数降序" checked', preview)
        for key in ("ticker", "price", "change", "volume", "ratio", "posts"):
            for direction in ("asc", "desc"):
                self.assertIn(f'for="board0-{key}-{direction}"', preview)

    def test_instruction_language(self):
        self.assertEqual(radar.language("@stock-radar 今天看 $NVDA"), "zh")
        self.assertEqual(radar.language("Review $ANT https://example.com/中文"), "en")
        self.assertEqual(radar.language(""), "zh")

    def test_bilingual_snapshot_and_override(self):
        import json
        from tempfile import TemporaryDirectory
        report = radar.parse(feed())
        social = dict(day=report["day"], window="ET", items={
            "TEST0": dict(summary={"zh": "成交量上升", "en": "Volume rose <today>"}, links=[])
        })
        with TemporaryDirectory() as folder:
            snapshot, posts = Path(folder) / "data.json", Path(folder) / "posts.json"
            snapshot.write_text(json.dumps(report), encoding="utf-8")
            posts.write_text(json.dumps(social), encoding="utf-8")
            for extra, lang in [([], "en"), (["--lang", "zh"], "zh")]:
                argv = ["radar", "--snapshot", str(snapshot), "--social", str(posts),
                        "--out", folder, "--prompt", "Show active stocks", *extra]
                with patch.object(sys, "argv", argv), patch("builtins.print"):
                    radar.main()
                page = next(Path(folder).glob("*.html")).read_text(encoding="utf-8")
                preview = page.split("<script>")[0]
                self.assertIn(f'<html lang="{lang}">', preview)
                switch = preview.split('id="english"', 1)[1].split(">", 1)[0]
                self.assertEqual("checked" in switch, lang == "en")
                for phrase in ("成交量上升", "Volume rose &lt;today&gt;", "Most active", "成交股数"):
                    self.assertIn(phrase, preview)
