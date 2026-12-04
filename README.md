#EC Hot Map - Date-aware prototype
Files
public/index.html: Leaflet map and date-aware interface.
public/data/incidents.json: incident data used by the map.
wrangler.jsonc: keep the existing Worker configuration with assets.directory set to ./public.
Deploy
The existing Cloudflare Worker deployment command remains:
npx wrangler deploy
No build command or API token changes are required for this front-end batch.
Data format
The JSON file contains an incidents array. Each record has:
id: stable unique record identifier
event_time: ISO 8601 timestamp for when the event happened
reported_time: ISO 8601 timestamp for when the source reported it
lat, lng: coordinates
category: crime, traffic, fire, or other
description, source
approximate_time: whether the event time is approximate
All included records are fictional demo data. They must be replaced before presenting the map as real incident activity.
Current functionality
Day view filters records to the selected calendar date and reveals records up to the selected hour.
Month and Year views show all records in the selected calendar period.
Day playback advances through the selected day's hours.
Month/year are overview modes; cross-date playback is a later feature.