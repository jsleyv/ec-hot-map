
# EC Hot Map

## Date-Aware Incident Map Prototype

**Location:** Elizabeth City, North Carolina  
**Status:** Working front-end prototype  
**Hosting:** Cloudflare Workers  
**Repository:** ec-hot-map

Live site: https://ec-hot-map.jsleyv.workers.dev

---

## Project Overview

EC Hot Map is a map-based incident activity visualization project designed to display publicly reported incidents over time.

The goal is to collect publicly available incident information, organize it by location and timestamp, and display activity through an interactive map.

The map will eventually support daily, monthly, and yearly views, including animated playback of historical activity.

## Current Project Structure

```text
ec-hot-map/
├── public/
│   ├── index.html
│   └── data/
│       └── incidents.json
├── wrangler.jsonc
└── README.md
```

## Current Features

- Leaflet interactive map
- OpenStreetMap tiles
- Elizabeth City map center
- Incident category markers
- Category color legend
- Calendar date selection
- Daily timeline with hourly playback
- Monthly incident overview
- Yearly incident overview
- Incident count display
- Incident detail popups
- Separate incident JSON data file

## Incident Data Structure

Incident records are stored separately in:

`public/data/incidents.json`

Each incident should contain:

| Field | Description |
|---|---|
| id | Unique incident identifier |
| event_time | When the incident occurred |
| reported_time | When the incident was reported |
| lat | Latitude |
| lng | Longitude |
| category | Incident classification |
| description | Incident description |
| source | Original reporting source |
| approximate_time | Whether the event time is approximate |

### Timestamp distinction

Two timestamps are important:

- `event_time`: When the actual incident occurred.
- `reported_time`: When the information became publicly available.

These must remain separate to preserve historical accuracy.

## Incident Categories

Current categories:

- Crime
- Traffic
- Fire
- Other

## Deployment

The project uses Cloudflare Workers with Wrangler.

Current deployment command:

```bash
npx wrangler deploy
```

Static assets are served from:

```json
"assets": {
  "directory": "./public"
}
```

No separate build command is currently required.

## Development Roadmap

### 1. Foundation

- [x] Create GitHub repository
- [x] Establish main branch
- [x] Create initial map
- [x] Configure Cloudflare Worker
- [x] Deploy working website
- [x] Separate website from incident data

### 2. Date-Aware Map

- [x] Add calendar date selection
- [x] Add day view
- [x] Add month overview
- [x] Add year overview
- [x] Add event and report timestamps
- [x] Add hourly playback
- [ ] Add cross-date playback
- [ ] Add historical date navigation

### 3. Map Visualization

- [x] Category markers
- [x] Incident popups
- [ ] Heatmap layer
- [ ] Adjustable heat radius
- [ ] Time-based marker fading
- [ ] Rolling activity window
- [ ] Category filters
- [ ] Improved mobile controls

### 4. Data Architecture

- [x] Separate JSON data file
- [x] Establish timestamp fields
- [x] Establish incident categories
- [ ] Add duplicate detection
- [ ] Add record validation
- [ ] Handle missing timestamps
- [ ] Handle approximate locations
- [ ] Add source attribution and references

### 5. Automated Collection Engine

- [ ] Identify public agency feeds and news sources
- [ ] Build Python collection script
- [ ] Parse publicly available reports
- [ ] Extract incident dates and times
- [ ] Extract geographic locations
- [ ] Geocode incident locations
- [ ] Validate incoming records
- [ ] Detect duplicate reports
- [ ] Generate updated JSON data
- [ ] Configure scheduled GitHub Actions
- [ ] Test automatic updates

### 6. Historical Analysis

- [ ] Daily activity history
- [ ] Monthly activity comparisons
- [ ] Yearly activity comparisons
- [ ] Historical playback
- [ ] Activity trends
- [ ] Time-based heatmap animation

### 7. Reliability and Completion

- [ ] Test mobile performance
- [ ] Handle unavailable data sources
- [ ] Document collection sources
- [ ] Verify historical timestamps
- [ ] Keep data aggregated and non-sensitive
- [ ] Document project architecture

---

## Next Development Milestone

**Build the automated collection engine.**

The date-aware map and separate data structure provide the foundation.

The next major component will collect public information, process incident records, and update `incidents.json` automatically.

## Architecture Principles

The project has three primary responsibilities:

1. **Collection engine:** Finds and processes public incident information.
2. **Data layer:** Stores validated incident records and timestamps.
3. **Map interface:** Displays incidents and lets users explore activity over time.

Keeping these components separate will allow the project to grow without turning the map into one enormous application file.

## Data Integrity Notice

Current sample incidents are fictional demonstration records.

They do not represent actual police, fire, traffic, or emergency calls.

Future incident data should come from documented public sources. Approximate or unknown information should be labeled honestly.

---

**EC Hot Map**  
Elizabeth City, North Carolina
