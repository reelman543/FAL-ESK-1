import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yenile


class PlaylistTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / "channels.json"
        self.output = self.root / "kanallar.m3u"
        self.channels = [
            {"id": "one", "name": "Birinci Kanal", "url": "https://example.com/one"},
            {"id": "two", "name": "İkinci Kanal", "url": "https://example.com/two"},
        ]
        self.config.write_text(json.dumps(self.channels), encoding="utf-8")

    @patch("yenile.resolve", side_effect=["https://example.com/a.m3u8", "https://example.com/b.m3u8"])
    def test_names_and_urls(self, mock):
        self.assertEqual(yenile.update(self.config, self.output), 0)
        text = self.output.read_text(encoding="utf-8")
        self.assertIn('#EXTINF:-1 tvg-id="two",İkinci Kanal\nhttps://example.com/b.m3u8', text)
        self.assertTrue(text.startswith("#EXTM3U\n"))

    @patch("yenile.resolve", side_effect=[OSError(), "https://example.com/new.m3u8"])
    def test_preserves_previous_on_failure(self, mock):
        self.output.write_text('#EXTM3U\n#EXTINF:-1 tvg-id="one",Eski\nhttps://example.com/old.m3u8\n', encoding="utf-8")
        self.assertEqual(yenile.update(self.config, self.output), 1)
        self.assertIn("https://example.com/old.m3u8", self.output.read_text(encoding="utf-8"))

    def test_duplicate_ids_rejected(self):
        self.channels[1]["id"] = "one"
        self.config.write_text(json.dumps(self.channels), encoding="utf-8")
        with self.assertRaises(ValueError):
            yenile.read_channels(self.config)

    @patch("yenile.resolve", side_effect=OSError())
    def test_failure_preserves_file(self, mock):
        self.output.write_text("#EXTM3U\n", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            yenile.update(self.config, self.output)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "#EXTM3U\n")


if __name__ == "__main__":
    unittest.main()
