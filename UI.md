# UI.md: the AirCast NCR site

Read this before any work in `site/`. The site is built in Stage 5 (May), with the accuracy page added in Stage 6. The map page is the one part of the project the AI may write in full; Venkatesh reviews it and must be able to explain it.

Who builds it: the `site-builder` helper agent (`SUBAGENTS.md`), working only inside `site/`, in its own git worktree on the `stage5/site` branch. It follows this file exactly. Changes to the data contract in section 3 are agreed with Venkatesh by the main session first, because the publish job on the server writes those files. `reviewer` and Venkatesh read every site branch before it merges.

## 1. Principles

1. **Static first.** The site is plain files on GitHub Pages. It reads forecast files that the home server publishes every hour. It must work fully even when the API is down.
2. **Mobile first.** Most visitors open it on a phone in Delhi NCR. Design for a 360 px wide screen first, then widen.
3. **Honest.** Always show how fresh the forecast is, show a likely range rather than one number, and say plainly that this is a student project, not official health advice.
4. **Fast on a weak connection.** First view under about 300 KB of our own files, excluding map tiles. No framework.
5. **Readable by everyone.** Colour never carries meaning alone; every category also has a word.

## 2. Stack (defaults; change here if you change them)

- HTML, CSS and vanilla JavaScript (ES modules). No build step at first; add one only if Venkatesh agrees.
- **MapLibre GL JS** for the map, loaded from a pinned version.
- Base map: a free vector or raster style that allows this use; credit it and OpenStreetMap in the map's attribution.
- Charts: hand-drawn SVG or one small charting library, chosen with Venkatesh. Keep it to one.
- Hosting: GitHub Pages, deployed by GitHub Actions on merge to `main`.

```
site/
├── index.html          # map + location panel
├── sources.html        # source split explained
├── accuracy.html       # Stage 6
├── about.html          # method, credits, disclaimer
├── css/
│   ├── tokens.css      # design tokens (section 6)
│   └── main.css
├── js/
│   ├── main.js
│   ├── map.js
│   ├── panel.js
│   ├── chart.js
│   ├── data.js         # fetches and validates forecast files
│   └── aqi.js          # categories, colours, labels
└── data/               # written by src/aircast/publish/, never by hand
```

## 3. Data the site reads (the contract)

Written by `src/aircast/publish/` every hour. Shapes below are the default; agree any change in this file first, and add a CI check that the published files match it.

**`data/latest.json`** (small, loaded first)

```json
{
  "run_id": "2027-05-10T06:00Z",
  "generated_at_utc": "2027-05-10T06:07:12Z",
  "model_version": "lgbm-2027-05-03",
  "horizons_h": [0, 6, 12, 24, 48, 72],
  "map_files": { "0": "map/2027-05-10T06/h00.json", "6": "map/2027-05-10T06/h06.json" },
  "series_index": "series/2027-05-10T06/index.json",
  "stations_file": "stations/latest.json",
  "fallback": false
}
```

- `fallback: true` means the system fell back to the CAMS forecast because its own inputs failed. The site must say so.

**`map/<run>/hNN.json`**: one file per map horizon, H3 cell id to PM2.5 median, compact (for example two parallel arrays). The map only needs the median per cell for the selected horizon.

**`series/<run>/<parent_cell>.json`**: the full 72-hour series for every cell, split into shards by a coarser parent H3 cell, so tapping a point downloads one small shard. Each cell has hourly median, lower and upper bounds (the quantile range), and the source split for the next 24, 48 and 72 hours.

**`stations/latest.json`**: each monitor's location, last reading, time of that reading, and whether it's currently reporting.

Grid size: the plan says roughly 500 m hexagons. H3 resolution 8 is the closest fit (check the cell size in the H3 docs before fixing it). If files get too big for all of NCR, start with Delhi and grow.

## 4. Screens

### 4.1 Map (home, `index.html`)

The whole screen is the map, with a thin top bar and a bottom sheet.

- **Top bar:** site name, a search box ("Search a place in Delhi NCR"), a "Use my location" button, and a freshness chip: "Updated 7 min ago" (turns amber after 90 minutes, red after 3 hours, with the words "Forecast may be out of date").
- **Hex layer:** each cell coloured by its AQI category at the selected horizon, about 60% opacity so streets show through.
- **Station dots:** small circles for monitors; grey with a slash when not reporting.
- **Time control:** a row of chips above the bottom sheet: Now, +6 h, +12 h, +24 h, +48 h, +72 h. The chosen chip shows the IST time it means ("Tomorrow 11 AM").
- **Legend:** collapsible, the six categories with words and PM2.5 ranges.
- Tapping anywhere opens the location panel for that point.
- Fallback banner when `fallback` is true: "Our model's inputs are down, so this shows the CAMS forecast for now."

### 4.2 Location panel (bottom sheet on mobile, side panel from 900 px)

Opened by a tap, a search or "Use my location". Three states: peek (category and number), half, full.

1. **Headline:** place name, category word in its colour, PM2.5 median in µg/m³, and the range ("likely 140 to 190").
2. **72-hour chart:** a line for the median with a shaded band for the range, category colour bands behind, a "now" marker, IST times on the x-axis. Tap or drag to read any hour.
3. **What it means:** one short health line for the category (sensitive groups first). Wording reviewed against CPCB's own category advice.
4. **Where it comes from:** a single stacked bar for tomorrow: crop fires, weather, local activity, regional background, with percentages and words. Link: "How we split this" (to `sources.html`).
5. **Nearest monitor:** name, distance, last real reading and its time. Says "not reporting" honestly when it's down.
6. **Share:** copies a link with the coordinates and horizon in the URL.

### 4.3 Sources (`sources.html`)

- Plain-language explanation of how the split works: the model's SHAP values grouped into four sources, plus a "no fires" version of the forecast.
- For the selected place: stacked bars for 24, 48 and 72 hours ahead; a small chart of "forecast" versus "forecast with no fires".
- A note comparing the approach with IITM's Decision Support System, written by Venkatesh (no scraped numbers).
- A clear line that attribution is an estimate from the model, not a measurement.

### 4.4 Accuracy (`accuracy.html`, Stage 6)

- Live error by horizon (24, 48, 72 h) for the last 4 weeks, next to persistence and CAMS.
- How often the real value fell inside the shown range.
- Which model version is live and when it was promoted.
- Stations that went silent this week.
- Updated by the same hourly publish job.

### 4.5 About (`about.html`)

- What the site is, in three sentences.
- **Disclaimer:** "AirCast NCR is a student project. It is not official health advice. For official information, use CPCB and government sources."
- Method summary and a link to the model card and the write-up.
- **Credits (required):** OpenAQ and the original providers (CPCB, DPCC and others), NASA FIRMS, Open-Meteo (CC BY 4.0), Copernicus ERA5 and Sentinel-5P, OpenStreetMap contributors (ODbL), and the base map provider.
- Source code link.

## 5. AQI categories

Use India's National Air Quality Index categories. **Before shipping, check the breakpoints, labels and colours against CPCB's official AQI documents** and update this table; the values below are the commonly published ones.

| Category | AQI | PM2.5 (µg/m³, 24-hour) | Fill colour | Text on white |
|---|---|---|---|---|
| Good | 0 to 50 | 0 to 30 | `#00B050` | `#00692F` |
| Satisfactory | 51 to 100 | 31 to 60 | `#92D050` | `#3F6B12` |
| Moderate | 101 to 200 | 61 to 90 | `#FFFF00` | `#6B6B00` |
| Poor | 201 to 300 | 91 to 120 | `#FF9900` | `#9A4D00` |
| Very Poor | 301 to 400 | 121 to 250 | `#FF0000` | `#B00000` |
| Severe | 401 to 500 | over 250 | `#C00000` | `#7A0000` |

Rules:

- The official AQI uses averages (24-hour for PM2.5). An hourly forecast value is not an official AQI. Label numbers as "PM2.5 forecast" and the category as "AQI category (based on PM2.5)", and explain this on the About page.
- **Fill colours** are for map cells, chart bands and chips. **Text colours** are for category words on light backgrounds; check every pair reaches 4.5:1 contrast and adjust if not.
- Category words always appear next to colour.

## 6. Design tokens (`css/tokens.css`)

```css
:root {
  /* surfaces and text */
  --bg: #FFFFFF;
  --surface: #F6F7F9;
  --surface-raised: #FFFFFF;
  --border: #DADDE3;
  --text: #14171C;
  --text-muted: #5A6170;
  --accent: #1F5FBF;          /* links, focus, selected chip */
  --warning: #B26A00;         /* stale data */
  --danger: #B00020;          /* errors, very stale data */

  /* AQI fills and text: see the table in section 5 */
  --aqi-good: #00B050;          --aqi-good-text: #00692F;
  --aqi-satisfactory: #92D050;  --aqi-satisfactory-text: #3F6B12;
  --aqi-moderate: #FFFF00;      --aqi-moderate-text: #6B6B00;
  --aqi-poor: #FF9900;          --aqi-poor-text: #9A4D00;
  --aqi-very-poor: #FF0000;     --aqi-very-poor-text: #B00000;
  --aqi-severe: #C00000;        --aqi-severe-text: #7A0000;

  /* type: system fonts, nothing to download */
  --font: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
  --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  --text-xs: 0.75rem; --text-sm: 0.875rem; --text-md: 1rem;
  --text-lg: 1.25rem; --text-xl: 1.75rem; --text-2xl: 2.5rem;
  --weight-regular: 400; --weight-medium: 500; --weight-bold: 700;

  /* spacing (4 px scale) */
  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
  --space-6: 24px; --space-8: 32px;

  /* shape and motion */
  --radius-sm: 6px; --radius-md: 12px; --radius-lg: 20px;
  --shadow-sheet: 0 -4px 16px rgba(0, 0, 0, 0.12);
  --duration: 180ms;
  --tap-target: 44px;
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0F1216; --surface: #171B21; --surface-raised: #1E232B;
    --border: #2C323C; --text: #ECEEF2; --text-muted: #A3AAB8;
    --accent: #6EA4FF;
  }
}

@media (prefers-reduced-motion: reduce) {
  :root { --duration: 0ms; }
}
```

In dark mode, keep AQI fills the same and use light text on dark surfaces; check contrast again.

Breakpoints: base styles for under 600 px, `min-width: 600px` for large phones and small tablets, `min-width: 900px` for the side-panel layout.

## 7. Accessibility

- Target WCAG 2.2 AA.
- Every interactive element reachable by keyboard, with a visible focus ring in `--accent`.
- Tap targets at least 44 by 44 px.
- The map is not the only way in: the search box and "Use my location" open the same panel, and the panel is plain HTML that screen readers can read.
- The 72-hour chart has a text summary ("Peaks at 210, Very Poor, tomorrow 8 AM; lowest 120, Poor, tomorrow 4 PM") and a "Show as table" toggle.
- Colour-blind check: view the map with a deuteranopia simulator; category words and the legend must still make it readable.
- Respect `prefers-reduced-motion` and `prefers-color-scheme`.
- Language attribute set; plain English, short sentences. A Hindi version is a later idea, not a Stage 5 task.

## 8. Behaviour and edge cases

- **Times:** data arrives in UTC; the site shows IST everywhere, with words like "Today", "Tomorrow" and the hour ("Tomorrow 8 AM").
- **Outside NCR:** a tap or search outside the grid shows "We only forecast for Delhi NCR."
- **Missing files:** if `latest.json` fails to load, show a clear message and the time of the last good forecast, not a blank map.
- **Bad data:** `data.js` checks each file's shape before using it and shows an error instead of drawing nonsense.
- **Location permission:** only asked when the user taps "Use my location"; never on page load. Coordinates are not sent anywhere; they're used in the browser to pick a cell.
- **No tracking:** no analytics scripts unless Venkatesh decides to add a privacy-friendly one later.
- **Caching:** forecast files use a short cache time; the site itself can cache longer.

## 9. Done-check for the site (Stage 5)

- `reviewer` has reviewed the site branch, and `site-builder` made no changes outside `site/`.

- On a mid-range phone over mobile data, the map and today's category show within about 3 seconds.
- Every screen in section 4 works with the API switched off.
- Lighthouse accessibility score of 90 or more, and a manual keyboard pass.
- Credits and the disclaimer are visible from every page.
- The freshness chip turns amber and red correctly when the publish job is stopped on purpose.
