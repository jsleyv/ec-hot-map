
"""Multi-city public-source collector for EC Hot Map.

This first version ingests verified public RSS/Atom feeds. It deliberately does
not guess coordinates or event times. Entries remain in a review queue until
those fields are verified by a future geocoding/review stage.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sources.rss import read_feed

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "config" / "cities"
REVIEW_DIR = ROOT / "data" / "review"

REVIEW_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default

    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    collected_at = datetime.now(timezone.utc).isoformat()
    total = 0
    errors = []

    for config_path in sorted(CONFIG_DIR.glob("*.json")):
        city = load_json(config_path, {})
        city_id = city.get("city_id")

        if not city_id:
            logging.error(
                "Skipping %s: missing city_id",
                config_path.name
            )
            continue

        output = REVIEW_DIR / f"{city_id}.json"

        existing = load_json(
            output,
            {"city_id": city_id, "items": []}
        )

        by_id = {
            item.get("id"): item
            for item in existing.get("items", [])
            if item.get("id")
        }

        sources = city.get("sources", [])

        logging.info(
            "%s: %d configured source(s)",
            city.get("city_name", city_id),
            len(sources)
        )

        for source in sources:
            if not source.get("enabled", False):
                continue

            if source.get("type") != "rss":
                logging.warning(
                    "Skipping unsupported source type: %s",
                    source.get("type")
                )
                continue

            configured = dict(source)
            configured["_city_id"] = city_id

            try:
                items = read_feed(configured)

                for item in items:
                    by_id[item["id"]] = item

                total += len(items)

                logging.info(
                    "Read %d candidate item(s) from %s",
                    len(items),
                    source.get("name")
                )

            except Exception as exc:
                message = (
                    f"{city_id}/{source.get('source_id')}: {exc}"
                )
                errors.append(message)
                logging.exception("Source failed: %s", message)

        payload = {
            "schema_version": 1,
            "city_id": city_id,
            "city_name": city.get("city_name"),
            "timezone": city.get("timezone", "UTC"),
            "collected_at": collected_at,
            "status": "review_queue",
            "notice": (
                "Candidates are not map-ready. Verify event time "
                "and location before publishing."
            ),
            "items": sorted(
                by_id.values(),
                key=lambda x: x.get("reported_time") or "",
                reverse=True
            )
        }

        output.parent.mkdir(parents=True, exist_ok=True)

        output.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8"
        )

    summary = {
        "collected_at": collected_at,
        "candidate_items_seen": total,
        "errors": errors
    }

    (ROOT / "collector-run-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8"
    )

    logging.info(
        "Finished. %d candidate item(s); %d source error(s).",
        total,
        len(errors)
    )


if __name__ == "__main__":
    main()
