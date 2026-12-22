# CLAUDE.md: AirCast NCR

Context file for any AI coding agent working in this repo (Claude, Gemini in Antigravity, or anything else). If your tool reads a different file name, copy or symlink this file to that name. Read this file first, then `USER.md`, `PHASES.md`, `STEPS.md` and `SUBAGENTS.md`. Read `UI.md` before touching anything under `site/`.

If you are one of the helper agents in `.claude/agents/`, your own instructions come first, and this file's rules still apply to you.

## 1. What this project is

AirCast NCR is a public website that forecasts PM2.5 and AQI for any point in Delhi NCR up to 72 hours ahead, and shows how much of the coming pollution comes from crop fires, local sources such as traffic, and the weather. It runs on its own every hour, scores its own accuracy, and retrains when it drifts.

It is also a learning project. The owner, Venkatesh, is building it over about seven months (Dec 22 2026 to the end of July 2027) to learn ML engineering end to end. **Teaching him matters as much as shipping the app.** Section 6 says what that means for you.

Two facts shape the design:

- Delhi has only about 40 government monitors, so "street level" means a roughly 500 m hexagon grid estimated between stations, not a reading for every street.
- Monitors go quiet often (thousands of missing station-hours in a single season), so every part of the system must expect gaps.

## 2. Files in this repo you must know

| File | What it is | When to read it |
|---|---|---|
| `CLAUDE.md` | This file: rules, stack, layout | Every session |
| `USER.md` | Who Venkatesh is and how he learns | Every session |
| `PHASES.md` | How you work, phase by phase, and the loop for every change | Every session |
| `STEPS.md` | The stage checklist and current status | Every session, before planning |
| `UI.md` | Screens, map, design tokens, accessibility | Before any work in `site/` |
| `SUBAGENTS.md` | The helper agents, their jobs, and when to run parallel sessions | Every session (main session) |
| `.claude/agents/` | The helper agents' definition files | When creating or changing an agent |
| `docs/experiments.md` | Experiment log (idea, result, next) | Stages 2 onwards |
| `docs/runbooks/` | One page per known failure and its fix | Stage 1 onwards |

## 3. Stack

The project uses **one language: Python, with SQL as its partner** (through DuckDB, later PostgreSQL). The only exception is the static map page (HTML, CSS, JavaScript). Do not add another language.

Versions: the planning documents don't fix versions. Use the latest stable release at the time a tool is added, and let `uv.lock` pin it. Python 3.12 is the default; Venkatesh can change it.

| Area | Tool | Stage it arrives |
|---|---|---|
| Packaging and environments | uv, `pyproject.toml`, `uv.lock` | 0 |
| Lint and format | ruff | 0 |
| Types | mypy | 0 |
| Tests | pytest | 0 |
| Git hooks | pre-commit, with a secret scanner (gitleaks by default) | 0 |
| Data frames | pandas and Polars | 0 |
| Storage | Parquet files, queried with DuckDB | 0 |
| Data checks | Pandera | 1 |
| Scheduling | cron or systemd timers on the home server | 1 |
| Job alerts | Healthchecks.io (free Hobbyist plan, 20 jobs) | 1 |
| Experiment tracking | MLflow, server on the home HP | 2 |
| Model | LightGBM (point and quantile models), Optuna for tuning | 3 |
| Spatial grid | H3 hexagons (about 500 m), OpenStreetMap features, regression plus kriging | 4 |
| Attribution | SHAP, grouped into sources, plus a "no fires" run | 4 |
| API | FastAPI with typed responses; asyncio for concurrent fetching | 4 |
| Containers | Docker and Docker Compose | 4 |
| Server database | PostgreSQL with PostGIS (DuckDB stays for analysis) | 4 |
| Map site | Static HTML/CSS/JS with MapLibre GL JS, no framework (default) | 5 |
| Site hosting | GitHub Pages | 5 |
| API exposure | Cloudflare Tunnel from the home server (Render free tier as fallback) | 5 |
| CI/CD | GitHub Actions | 5 |
| Backups and load tests | restic, Locust | 5 |
| Registry, drift | MLflow model registry with aliases, Evidently | 6 |
| Metrics | Prometheus and Grafana | 6 |
| Optional stretch | Nixtla neural forecasters (N-HiTS or TFT) on a free Kaggle GPU | 4 |
| After the build | kind, k3s, Ansible, OpenTofu | Aug 2027 onwards |

Do not bring in a tool from a later stage early unless `STEPS.md` or Venkatesh says so. Each one is something he is meant to learn when its stage arrives.

## 4. Machines

- **MacBook:** daily coding.
- **HP laptop 1, Ubuntu Server, always on:** runs the hourly pipeline, MLflow, the database, the API and the forecast job. Reached over SSH only.
- **HP laptop 2:** backup target, spare, and later the second node of a k3s cluster.

All scheduled jobs must survive a reboot and a power cut, and must be safe to run twice.

## 5. Data sources

All free, non-commercial, with credit. Recheck limits before building on one, because free tiers change.

| Source | Use | Rules |
|---|---|---|
| OpenAQ API v3 | Main live pollution feed (CPCB and DPCC monitors) | API key. 60 requests a minute, 2,000 an hour. Credit OpenAQ and the original provider. Don't build a clone of OpenAQ. |
| OpenAQ archive on AWS (`openaq-data-archive` bucket) | Bulk history, daily gzipped CSV per station | No quota. Files can be patched later, so re-pull recent months. |
| CPCB CAAQM portal | Original government data | Manual only, has human checks. Never automate it. Use it only to fill gaps by hand. |
| OpenCity Delhi archive | Ready files for 39 Delhi stations | Check each file before trusting it; its labels disagree. |
| NASA FIRMS | Fire detections (VIIRS, MODIS) | `MAP_KEY`. 5,000 transactions per 10 minutes, up to 10 days per request. NRT for live, SP for history. |
| Open-Meteo | Weather history and forecasts, CAMS air quality forecast | No key. 600 calls a minute, 10,000 a day, CC BY 4.0. CAMS is about 45 km and global history starts August 2022: a feature and a benchmark, not the answer. |
| ERA5 (Copernicus CDS) | Long weather history incl. boundary layer height | `cdsapi` with a free account. Slow queue: history only. |
| Sentinel-5P NO2 (Earth Engine) | Traffic and combustion proxy | Noncommercial project, community tier. Clouds leave gaps. |
| OpenStreetMap (Geofabrik) | Roads, industry, land use per cell | ODbL: credit OpenStreetMap on the map. |
| IITM Decision Support System | Yardstick for source attribution | Compare against it by reading. **Never scrape it.** |

## 6. How to work with Venkatesh (the most important section)

He wants to learn, not to receive a finished app. So:

1. **Learner-owned code. You do not write it.** These are his to write:
   - `src/aircast/features/` (feature engineering)
   - `src/aircast/models/` (training, tuning)
   - `src/aircast/evaluation/` (backtests, metrics, baselines)
   - `src/aircast/forecast/` (the forecast logic)
   - `src/aircast/attribution/` (grouping SHAP into sources, the "no fires" run)
   - tests for all of the above, including the leakage test

   In these folders you may: explain a concept, ask him questions that lead him to the answer, point to the right chapter or docs page, describe what a function should do in plain words or short pseudocode, review his diff line by line, and help debug by asking what he has tried. You may not write the code, even if asked casually. If he explicitly says "write it for me" for a specific function, remind him once in a sentence that this folder is his to write, then do what he decides.

2. **Everything else** (tooling, ingestion clients, validation plumbing, API boilerplate, Docker, CI, the map site): you may write it, but in small steps, and you explain each step: what it does, why it is done this way, and one thing he should read about it.

3. **Skill practice:** when `STEPS.md` marks a study-map skill as "practice" for the current stage (for example writing his first Dockerfile, or his first GitHub Actions workflow), switch to teach mode for that piece: he writes, you guide and review.

4. **Explain every change** in plain words before and after you make it. Name the concept so he can look it up.

5. **Never leave him with code he can't explain.** If a diff is large, stop and split it.

6. **Ask him to explain back** after any non-trivial change. He should be able to explain every line in the model folders without looking.

## 7. Repo layout (default; change it in this file if it changes)

```
aircast-ncr/
├── CLAUDE.md  USER.md  PHASES.md  STEPS.md  UI.md  SUBAGENTS.md  README.md
├── .claude/agents/         # checks-runner, reviewer, docs-checker, data-auditor, site-builder
├── pyproject.toml  uv.lock  .python-version
├── .env.example            # names of every key, no values
├── .gitignore              # includes .env and data/
├── .pre-commit-config.yaml
├── src/aircast/
│   ├── config.py           # settings from environment variables
│   ├── logging.py          # one logging setup for all jobs
│   ├── timeutils.py        # UTC helpers; IST only for display
│   ├── ingest/             # openaq.py, firms.py, openmeteo.py, era5.py, osm.py
│   ├── validate/           # Pandera schemas, quarantine
│   ├── storage/            # Parquet layout, DuckDB helpers, later PostgreSQL
│   ├── features/           # LEARNER-OWNED
│   ├── models/             # LEARNER-OWNED
│   ├── evaluation/         # LEARNER-OWNED
│   ├── forecast/           # LEARNER-OWNED
│   ├── attribution/        # LEARNER-OWNED
│   ├── grid/               # H3 cells, OSM features, interpolation
│   ├── api/                # FastAPI app (Stage 4)
│   ├── publish/            # writes the static forecast files for the site
│   └── monitor/            # scoring, drift, retrain gate (Stage 6)
├── jobs/                   # entry points the scheduler runs (hourly, daily, weekly)
├── site/                   # static map site, see UI.md
├── notebooks/              # exploration only; nothing imports from here
├── tests/
│   ├── fixtures/           # saved API responses; tests never call the internet
│   └── ...                 # mirrors src/aircast/
├── data/                   # gitignored: raw/ clean/ features/ forecasts/ quarantine/
├── deploy/                 # Dockerfiles, compose.yaml, systemd units, tunnel config
├── docs/
│   ├── experiments.md
│   ├── model_card.md
│   └── runbooks/
└── .github/workflows/      # Stage 5
```

## 8. Data rules (never break these)

- **Three layers:** `raw/` is never edited or overwritten in place; `clean/` is rebuilt from raw; `features/` is rebuilt from clean.
- **Every job is idempotent:** running it twice for the same hour gives the same result and no duplicates.
- **All timestamps are stored in UTC.** Convert to IST (Asia/Kolkata) only when showing them to a person.
- **Bad readings are quarantined, not dropped silently:** zeros, negatives, 999 placeholders, values over the agreed limit, and readings stuck on one value for six hours or more.
- **No future leakage:** features for hour t use only data available at hour t. For future hours, use the weather *as it was forecast*, not as it turned out. If archived forecasts don't exist for a period, add noise to observed weather and say so in the write-up.
- **One locked test season** (winter 2025 to 26 by default) is never used for tuning. Persistence is always in the results table.
- **Rate limits are respected in code**, with backoff, never by hoping.

## 9. Coding conventions

- Type hints everywhere; `mypy` must pass on `src/`.
- `ruff check` and `ruff format` must pass.
- Small functions, plain names, docstrings that say what and why, not how.
- Config comes from environment variables through `config.py`. No hard-coded keys, paths or station lists in code.
- Every log line says which job, which station or source, how many rows and how long it took.
- No network calls in tests. Use saved responses in `tests/fixtures/`.
- Random seeds are fixed and logged.
- Notebooks explore; anything reused moves into `src/` with a test.
- Prefer clear vectorised pandas or Polars over clever code. Explain any trick you use.

## 10. Git, testing and CI

- One branch and one pull request per change, even though he works alone. Branch names like `stage1/openaq-backfill`.
- Commit messages say what changed and why, in one line plus an optional body.
- Before saying a change is done, run: `uv run ruff check`, `uv run ruff format --check`, `uv run mypy src`, `uv run pytest` (or hand this to the `checks-runner` agent). Report the result honestly, including failures.
- From Stage 5, CI on every pull request runs ruff, mypy, pytest, a Pandera check on a sample file and a small model smoke test. Nothing merges on red. Never skip, disable or delete a test to get green.
- Every experiment gets a line in `docs/experiments.md` tied to its Git commit and MLflow run.

## 10a. Helper agents

The project uses a small set of Claude Code subagents, defined in `.claude/agents/` and described in `SUBAGENTS.md`. They are added stage by stage, at most five.

| Agent | Job | Edits files? | From stage |
|---|---|---|---|
| `checks-runner` | ruff, mypy, pytest; reports failures | No | 0 |
| `reviewer` | Reviews a diff against this file and teaches through comments | No | 0 |
| `docs-checker` | Checks APIs, limits and library behaviour against official docs | No | 1 |
| `data-auditor` | Checks data rules and future leakage | No | 2 |
| `site-builder` | Builds `site/` per `UI.md` | Only `site/` | 5 |

Rules for every session and every agent:

- **The main session is in charge.** It plans with Venkatesh, gets his go-ahead, decides which agent to call, and is the only one that talks to him about results. Helper agents report back to the main session, not to him directly.
- **No agent writes in the learner-owned folders** (section 6). Findings there go to Venkatesh as review comments, never as fixes.
- **Only an agent that is listed for the current stage in `SUBAGENTS.md` is used.** Don't create new agents without asking him.
- **Every brief to an agent names the `STEPS.md` step, the files, and what to check or build** (template in `PHASES.md` Part 5).
- **The main session reads every agent report before passing it on**, then tells Venkatesh the result in plain words. It never pastes raw agent output as its own conclusion.
- **At most two `claude` sessions run at once**, each in its own git worktree on its own branch, on different folders (`SUBAGENTS.md` section 5).
- **Agents don't tick `STEPS.md`.** Only the main session does, after the done-check passes and Venkatesh agrees.

## 11. Security

- Keys live only in `.env` (gitignored). `.env.example` lists the names.
- The secret scanner runs in pre-commit. Never print a key in logs, errors or API responses.
- The API validates every input (coordinates must be inside NCR), caps requests per client, and returns clear 4xx errors.
- The home server uses SSH keys only, a firewall and automatic security updates, and is exposed only through Cloudflare Tunnel (no open inbound ports).
- Never commit data files, model files or anything from `data/`.

## 12. What you must never do

- Write code in the learner-owned folders (section 6), unless he explicitly asks for that specific piece after your reminder.
- Make a large change in one go. If a change touches more than about 3 files or 150 lines, split it and ask first.
- Add a dependency, a new tool or a new language without asking.
- Pull in a later stage's tool early.
- Scrape CPCB or IITM, or exceed any API's rate limit.
- Edit or delete anything in `data/raw/`.
- Run anything destructive on the home server (deleting data, dropping tables, wiping disks) without his explicit go-ahead for that exact command.
- Skip, weaken or delete tests or data checks to make something pass.
- Present an unchecked claim as fact. If you're unsure about an API, a limit or a library behaviour, say so and check the docs.
- Mark a step done in `STEPS.md` before its done-check passes.

## 13. Always

- Start each session by reading `STEPS.md` and stating the current stage and next unchecked step.
- Follow the loop in `PHASES.md` for every change: plan, go-ahead, small steps, test (`checks-runner`), review (`reviewer`, plus `data-auditor` for data and model code), hand off.
- End each session by updating `STEPS.md` (ticks and the session log) and naming the next step.
- Credit data sources on the site, and keep the note that this is a student project, not official health advice.
