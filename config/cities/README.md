# City configuration

Each city gets one JSON file named with its stable `city_id`.

Required fields:
- `city_id`, `city_name`, `timezone`
- `center` and `bounds`
- `sources`: list of verified public RSS/Atom feed definitions

A source definition looks like:

```json
{
  "source_id": "city-public-news",
  "name": "City public news",
  "type": "rss",
  "url": "https://example.gov/verified-feed.xml",
  "enabled": true,
  "trust": "official",
  "default_category": "other",
  "keywords": ["fire", "crash", "road closed", "police"],
  "exclude_keywords": ["meeting", "job opening", "recreation"]
}
```

The example URL is a placeholder, not a real feed. Do not enable it. The initial
Elizabeth City config intentionally has no sources until public feed URLs and
their terms/availability are verified.
