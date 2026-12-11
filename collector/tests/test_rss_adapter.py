
"""Tests for the EC Hot Map RSS adapter."""

import unittest
from unittest.mock import Mock, patch

from sources.rss import read_feed, clean_text


SAMPLE_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>EC Hot Map Test Feed</title>
    <description>Controlled adapter test data</description>

    <item>
      <title>Road closure after vehicle crash</title>
      <link>https://example.org/news/road-closure</link>
      <description>
        Police report a vehicle crash causing a road closure.
      </description>
      <pubDate>Wed, 09 Dec 2026 15:30:00 GMT</pubDate>
      <guid>test-event-001</guid>
    </item>

    <item>
      <title>Community holiday festival announced</title>
      <link>https://example.org/news/festival</link>
      <description>Community celebration planned downtown.</description>
      <pubDate>Wed, 09 Dec 2026 16:00:00 GMT</pubDate>
      <guid>test-event-002</guid>
    </item>
  </channel>
</rss>
"""


class RSSAdapterTests(unittest.TestCase):

    def setUp(self):
        self.source = {
            "source_id": "adapter-test",
            "name": "Controlled Test Feed",
            "url": "https://example.org/test-feed.xml",
            "trust": "test_only",
            "default_category": "traffic",
            "keywords": ["crash", "road closure"],
            "exclude_keywords": [],
            "_city_id": "adapter-test"
        }

    @patch("sources.rss.requests.get")
    def test_filters_and_extracts_matching_entry(self, mock_get):
        response = Mock()
        response.content = SAMPLE_FEED
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        records = read_feed(self.source)

        self.assertEqual(len(records), 1)

        record = records[0]

        self.assertEqual(
            record["title"],
            "Road closure after vehicle crash"
        )
        self.assertEqual(record["city_id"], "adapter-test")
        self.assertEqual(record["category"], "traffic")
        self.assertEqual(record["source_type"], "test_only")
        self.assertIsNotNone(record["reported_time"])

        self.assertIsNone(record["event_time"])
        self.assertIsNone(record["lat"])
        self.assertIsNone(record["lng"])
        self.assertTrue(record["needs_review"])
        self.assertTrue(record["approximate_time"])

    @patch("sources.rss.requests.get")
    def test_ids_remain_stable_between_runs(self, mock_get):
        response = Mock()
        response.content = SAMPLE_FEED
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        first = read_feed(self.source)
        second = read_feed(self.source)

        self.assertEqual(first[0]["id"], second[0]["id"])

    @patch("sources.rss.requests.get")
    def test_rejects_non_https_feed_url(self, mock_get):
        self.source["url"] = "http://example.org/test-feed.xml"

        with self.assertRaises(ValueError):
            read_feed(self.source)

        mock_get.assert_not_called()

    def test_clean_text_removes_html_and_extra_whitespace(self):
        result = clean_text(
            "<p>Road closure</p>   after   a crash"
        )

        self.assertEqual(result, "Road closure after a crash")


if __name__ == "__main__":
    unittest.main()
