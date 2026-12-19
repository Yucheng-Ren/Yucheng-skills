import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/x-trend/scripts"))
from discovery import reader, signals


class DiscoveryTests(unittest.TestCase):
    def test_matched_hours(self):
        row = dict(hour=6, previous=2, comparable=True)
        self.assertEqual(signals(row), ["飙升"])
        self.assertEqual(signals(dict(row, comparable=False)), [])
        self.assertEqual(signals(dict(row, previous=None)), [])
        self.assertEqual(signals(dict(row, previous=0)), [])
        self.assertEqual(signals(dict(row, previous=0, first_seen_this_hour=True,
                                      hour_authors=2)), ["新兴"])
        self.assertEqual(signals(dict(active_replies=True)), [])
        self.assertEqual(signals(dict(hot=True, active_replies=True,
                                      opposing_sources=True)), ["热门", "争议"])

    def test_reader(self):
        for count in (1, 5, 30, 50):
            html = reader(dict(label=f"词{i}", title="<test>", weight=i,
                               brief="中文 & English", links={"X": "https://x.com/search?q=a"})
                          for i in range(count))
            self.assertNotIn("<test>", html)
            self.assertNotIn("<script", html)
            self.assertEqual(html.count("<article "), count)
            for i in range(1, count + 1):
                self.assertEqual(html.count(f'href="#xt-{i}"'), 1)
                self.assertEqual(html.count(f'id="xt-{i}"'), 1)
        with self.assertRaises(ValueError):
            reader([dict(weight=1, label="x", links={"bad": "javascript:alert(1)"})])


if __name__ == "__main__":
    unittest.main()
