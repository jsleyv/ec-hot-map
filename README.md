# EC Hot Map

Multi-city-ready public-information activity map. The existing Cloudflare Worker
frontend remains in `public/` and continues to read `public/data/incidents.json`.

## What this batch adds

- A shared Python collector for multiple city configurations.
- Per-city configuration under `config/cities/`.
- A respectful RSS/Atom reader for explicitly configured HTTPS public feeds.
- A separate candidate review queue under `data/review/`.
- Scheduled GitHub Actions workflow (every six hours) plus manual dispatch.
- Failure isolation: one failed source does not stop other sources/cities.

## Important: collection is not live yet

The Elizabeth City config intentionally has an empty `sources` list. We have not
verified a public RSS/Atom endpoint for the local sources yet. The first workflow
run will therefore produce an empty review queue. This is intentional: do not
invent feed URLs or collect from private dispatch systems.

The collector currently gathers candidate public reports, not verified
incidents. It does not guess incident time or coordinates. Candidates require
review and location/time verification before they can be published to the map.

## Add a verified feed

Edit `config/cities/elizabeth-city.json` and add an entry to `sources`:

```json
{
  "source_id": "unique-short-id",
  "name": "Readable source name",
  "type": "rss",
  "url": "https://official.example.gov/verified-feed.xml",
  "enabled": true,
  "trust": "official",
  "default_category": "other",
  "keywords": ["fire", "crash", "road closed", "police"],
  "exclude_keywords": ["meeting", "job opening"]
}
```

The URL above is illustrative only. Use a real, verified public feed URL.
Supported `trust` labels are descriptive; they do not automatically verify
individual claims.

To add another city, copy the config file, give it a unique `city_id`, and set
its timezone, center, geographic bounds, and verified sources. The shared
collector discovers every `config/cities/*.json` file automatically.

## Review queue versus published map data

- `data/review/<city_id>.json` contains unverified candidate reports.
- `public/data/incidents.json` remains the map's published dataset.
- This collector does **not** publish candidates automatically. That separation
  prevents unverified locations, timestamps, or duplicates from appearing on
  the public map.

A later batch will add human review/approval, geocoding, duplicate matching,
and controlled publishing into the map dataset.

## GitHub Actions

After this batch is uploaded to the `main` branch:
1. Open the repository's **Actions** tab.
2. Select **Collect public incident candidates**.
3. Choose **Run workflow** to test it manually.
4. Scheduled runs will occur every six hours after GitHub Actions is enabled.

The workflow commits only generated review data and the run summary.

## Cloudflare Worker

Keep `wrangler.jsonc` as-is, with assets directory `./public`.
The existing deployment remains:

`npx wrangler deploy`

This batch does not change the Worker architecture or frontend.
