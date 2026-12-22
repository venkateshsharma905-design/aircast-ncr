# STEPS.md: build and learning checklist

The single place that says where the project stands. Drawn from the build plan ("Delhi NCR air pollution forecaster: build and learning plan") and the engineering study map ("AirCast NCR: engineering study map"), both dated Dec 21 2026.

**How to use it**

- Work top to bottom. Don't start a stage until the previous stage's milestone passes.
- `[ ]` not started, `[~]` in progress, `[x]` done. Only tick `[x]` when the done-check passes.
- **Who** says who writes it: **V** = Venkatesh writes it himself, **AI** = the main coding session may write it (with explanation), **V+AI** = AI scaffolds, V writes the core, **site-builder** = the Stage 5 helper agent, in `site/` only.
- **Agents** after a step names extra helper agents for it (see `SUBAGENTS.md`). Every step also gets `checks-runner` before review and `reviewer` before merge, once they exist; that isn't repeated on each line.
- Skills are numbered as in the study map. Each has a "you know it when" check that Venkatesh does with the AI closed.
- Update the status block and the session log at the end of every session (see `PHASES.md`).

## Status

- **Current stage:** 0
- **Next step:** 0.2 (package works; waiting on Venkatesh's own pyproject.toml change and merge), then 0.3
- **Last updated:** 2026-12-22
- **Blocked on:** nothing

## Timeline

| Stage | Dates | Milestone in one line |
|---|---|---|
| 0 Set up | Dec 22 2026 to Jan 3 2027 | One command fills DuckDB with last week's data |
| 1 Data pipeline | January | Hourly pipeline runs 7 days unattended, with alerts |
| 2 Data and baselines | February | Baseline error table at 1 to 72 h on a locked winter |
| 3 Forecaster | March | LightGBM beats every baseline at 24, 48, 72 h |
| 4 Grid, sources, API | April | API in Docker returns forecast, range and source split for any point |
| 5 Ship it | May (finish by mid-May) | Public URL updating hourly, green CI badge |
| 6 Monitor and retrain | June and July | Two weeks hands-off, accuracy page, model card, write-up |
| After the build | From August 2027 | Kubernetes and infrastructure as code |

Exam dates are assumed (mid-semester around March, end-semester around late May). Change this table when the college calendar is known. Semester 2 starts Jan 4 2027.

---

## Stage 0: Set up (Dec 22 2026 to Jan 3 2027)

Two free weeks before semester 2: the heaviest tooling stretch.

**Steps**

- [x] 0.1 Create the public GitHub repo `aircast-ncr`; add these six .md files (CLAUDE, USER, PHASES, STEPS, UI, SUBAGENTS), a README stub, `.gitignore` (with `.env` and `data/`). **Who: AI**
- [~] 0.2 Set up the package with uv: `pyproject.toml`, `src/aircast/`, `uv.lock`, Python version pinned. **Who: AI, V makes one change himself**
- [ ] 0.3 Wire up ruff, mypy, pytest and pre-commit with a secret scanner. **Who: AI**
- [ ] 0.4 Sign up for keys: OpenAQ API key, NASA FIRMS MAP_KEY, Copernicus CDS account, Earth Engine noncommercial project. Put them in `.env`; list the names in `.env.example`. **Who: V** (sign-ups and any terms are his to accept)
- [ ] 0.5 Install Ubuntu Server on HP laptop 1; SSH in from the MacBook with a key. **Who: V, AI guides**
- [ ] 0.6 Write the OpenAQ client with rate limiting and a test that uses a saved response. **Who: AI writes client, V writes one test**
- [ ] 0.7 Script that pulls a week of hourly PM2.5 for every Delhi station into Parquet under `data/raw/`. **Who: V+AI**
- [ ] 0.8 DuckDB helper that loads it, and a notebook that plots all stations on one chart. **Who: V**
- [ ] 0.9 Shell script on the HP that pulls one hour of OpenAQ data into a dated log file, run hourly by cron or a systemd timer (study-map practice for skill 1). **Who: V, AI guides**
- [ ] 0.10 Save `checks-runner` and `reviewer` in `.claude/agents/` from `SUBAGENTS.md`, commit them, and try each once on step 0.6's PR. **Who: V, AI guides**

**Milestone (done-check):** from a fresh clone, `uv sync` then one command fills DuckDB with last week's data, and the notebook plots every station on one chart. `checks-runner` reports ruff, mypy and pytest all passing, and `reviewer` has reviewed at least one PR.

**Habits that start now:** one branch and one PR per change; V writes, AI reviews, V explains back; secrets only in `.env` plus the secret scanner; locked dependencies and fixed seeds.

**Skills to learn** (study map)

- [ ] 1 Linux and the shell. *You know it when:* a job fails overnight and you find out why from the logs alone, without rebooting.
- [ ] 2 Git and GitHub. *You know it when:* you can explain what a merge and a rebase each did to your history, and bring back a deleted branch with `git reflog`.
- [ ] 3 Python in depth (packaging, type hints, pytest). *You know it when:* a fresh clone installs with one `uv sync`, passes with one `pytest`, and mypy reports no errors.

**Read:** Missing Semester (shell, Git, command-line environment); McKinney ch 5 to 7; Kaggle Intro to SQL. **Metro:** Huyen ch 1 and 2; The Linux Command Line parts 1 and 2; Pro Git ch 1 to 3; mypy type hints cheat sheet.

---

## Stage 1: Data pipeline (January)

Classes start Jan 4. Run backfills on weekends and let the HP do the work.

**Steps**

- [ ] 1.1 Storage layout: `raw/` (never edited), `clean/`, `features/`, `quarantine/`; all timestamps UTC. **Who: AI, explained**
- [ ] 1.2 Backfill 2019 to 2026 for every NCR station from the OpenAQ AWS archive; re-pull recent months. **Who: V+AI** **Agents:** docs-checker
- [ ] 1.3 Backfill fires for Punjab and Haryana from FIRMS (SP for history). **Who: V+AI**
- [ ] 1.4 Backfill weather from ERA5, including boundary layer height. **Who: V+AI**
- [ ] 1.5 Pandera schema for raw readings: no negatives, an upper limit set after looking at the data, UTC timestamps, no value repeated 6 hours running, 999 placeholders; failing rows go to quarantine; one test per rule. **Who: V** (study-map practice for skill 5)
- [ ] 1.6 Hourly live jobs on the HP for OpenAQ, FIRMS NRT and Open-Meteo; every job idempotent. **Who: AI writes jobs, V writes the schedule** **Agents:** docs-checker
- [ ] 1.7 Logging: every line says job, station or source, rows and duration. **Who: AI**
- [ ] 1.8 Healthchecks.io ping for each job; a missed ping alerts the phone. **Who: V, AI guides**
- [ ] 1.9 Completeness chart: which stations have gaps, by hour. **Who: V**
- [ ] 1.10 First runbook page in `docs/runbooks/` for the most likely failure. **Who: V**
- [ ] 1.11 Three DuckDB queries: hourly completeness per station, 24-hour rolling average with a window function, the 10 worst days of each winter (study-map practice for skill 4). **Who: V**
- [ ] 1.12 Add `docs-checker` to `.claude/agents/`; use it to confirm OpenAQ, FIRMS and Open-Meteo limits before 1.6. **Who: V**

**Milestone (done-check):** the hourly pipeline runs unattended for 7 days, a phone alert arrives when a job fails (test it by breaking one on purpose), and the completeness chart shows which stations have gaps.

**Habits that start now:** raw data never edited and every job safe to run twice; Pandera checks that fail loudly; a phone alert and a runbook for every failure.

**Skills to learn**

- [ ] 4 SQL (DuckDB). *You know it when:* you write a query with a join, a group-by and a window function without looking anything up, and can say from EXPLAIN why it's slow.
- [ ] 5 Data validation (Pandera). *You know it when:* you plant ten errors in a file and the schema catches all ten, each with its station and hour.
- [ ] 13 Logging, monitoring and alerting, first half (logs and job alerts).

**Read:** Huyen ch 3 and 4; Kaggle Advanced SQL; McKinney ch 8, 10 and 11. **Metro:** PostgreSQL tutorial ch 2 and 3.

---

## Stage 2: Understand the data, set the bar (February)

**Steps**

- [ ] 2.1 Explore: daily cycle, winter inversions, Diwali, the Oct to Nov burning season. **Who: V**
- [ ] 2.2 Measure how many days fire smoke takes to reach Delhi. **Who: V**
- [ ] 2.3 Lock the test season (winter 2025 to 26 by default) and write it down in `docs/experiments.md`. **Who: V**
- [ ] 2.4 Backtest harness that replays the past hour by hour. **Who: V** **Agents:** data-auditor
- [ ] 2.5 Leakage test: features at hour t use only data up to t. **Who: V** **Agents:** data-auditor
- [ ] 2.6 Baselines: persistence, same hour yesterday, seasonal average, linear regression, CAMS forecast from Open-Meteo. **Who: V**
- [ ] 2.7 MLflow server on the HP; log every baseline backtest with commit, data range, parameters, error at 24/48/72 h and the chart (pulled forward from Stage 6, as the study map suggests). **Who: AI sets up server, V writes the logging**
- [ ] 2.8 `docs/experiments.md` started: idea, result, next, commit, run id. **Who: V**
- [ ] 2.9 Add `data-auditor` to `.claude/agents/`; run it on the backtest harness and the leakage test. **Who: V**

**Milestone (done-check):** one command prints a table of each baseline's error at 1 to 72 hours ahead on the locked winter, and every row has an MLflow run.

**Habits that start now:** the leakage test; one locked test season with persistence always in the table.

**Skills to learn**

- [ ] 10 Experiment tracking (MLflow). *You know it when:* you pick any number in your README and find the run, code and data behind it within two minutes.

**Read:** FPP ch 1 to 5 and 13; Géron ch 2 and 4; Kaggle Time Series; Huyen ch 6; MLOps Zoomcamp module 2.

---

## Stage 3: The forecaster (March)

Keep one light week for mid-semester exams.

**Steps**

- [ ] 3.1 Features: recent pollution, time of day, weather, fires. **Who: V** **Agents:** data-auditor
- [ ] 3.2 Fire feature: FIRMS fire energy counted only when the wind blows from those fields toward Delhi, lagged 1 to 3 days. **Who: V**
- [ ] 3.3 Forecast-weather handling: train future hours on weather as it was forecast; check whether archived forecasts cover your years; if not, add noise to observed weather and note it. **Who: V** **Agents:** docs-checker, data-auditor
- [ ] 3.4 One LightGBM model across all stations. **Who: V**
- [ ] 3.5 Quantile models for a likely range. **Who: V**
- [ ] 3.6 Tune with Optuna; log every run in MLflow. **Who: V**
- [ ] 3.7 Results table against every Stage 2 baseline at 24, 48, 72 h on the locked winter. **Who: V**

**Milestone (done-check):** LightGBM beats every Stage 2 baseline at 24, 48 and 72 hours on the held-out winter, with all runs in MLflow and logged in `docs/experiments.md`, and `data-auditor` reports no leakage blockers.

**Habits that start now:** experiment log tied to the Git commit.

**Read:** Géron ch 5 and 6; FPP ch 7 and 10; Kaggle Feature Engineering; Huyen ch 5.

---

## Stage 4: Street-level map, sources, API (April)

**Steps**

- [ ] 4.1 Cover NCR with about 500 m H3 hexagons. **Who: AI, explained**
- [ ] 4.2 OpenStreetMap features per cell: road density, distance to a highway, industry. **Who: V+AI**
- [ ] 4.3 Estimate between stations with regression plus kriging; validate by hiding one station at a time. **Who: V** **Agents:** data-auditor
- [ ] 4.4 Source split: group SHAP values into fires, weather, local activity, regional background. **Who: V** **Agents:** data-auditor
- [ ] 4.5 "No fires" version of the forecast. **Who: V**
- [ ] 4.6 Compare the split with IITM's DSS by reading it (no scraping); write the comparison. **Who: V**
- [ ] 4.7 FastAPI service: `/v1/forecast?lat=&lon=` with typed responses, NCR bounds check, per-client rate cap, no keys in responses or logs, a test for every error case. **Who: AI scaffolds, V writes validation and tests** (practice for skill 7) **Agents:** docs-checker (OWASP)
- [ ] 4.8 Fetch every station concurrently with asyncio while staying under OpenAQ's 60 requests a minute. **Who: V, AI guides**
- [ ] 4.9 Dockerfile for the API (non-root user, cached dependency layer). **Who: V, AI guides** (practice for skill 8)
- [ ] 4.10 Compose file: api, postgres (PostGIS), hourly worker; keys from `.env`. **Who: V+AI**
- [ ] 4.11 PostgreSQL + PostGIS: stations as points, H3 cells as polygons, "three nearest stations" with a spatial index, a forecasts table that later stores the real value. **Who: V**
- [ ] 4.12 Stretch: neural forecaster (N-HiTS or TFT via Nixtla) on a free Kaggle GPU; record whether it beats LightGBM. **Who: V**

**Milestone (done-check):** in Docker on the laptop, the API returns a 72-hour forecast, its range and a source split for any NCR coordinate, and rejects points outside NCR.

**Habits that start now:** API tests, input limits and rate limiting.

**Skills to learn**

- [ ] 6 PostgreSQL and PostGIS. *You know it when:* you can explain why a slow query is slow, fix it with an index, and restore the database from last night's backup.
- [ ] 7 API design and security. *You know it when:* every bad input gets a clear 4xx error and you can name the OWASP risk each protection blocks.
- [ ] 8 Docker and Compose. *You know it when:* you delete every container and volume except the database backup, run `docker compose up`, and the whole system comes back.
- [ ] 3 Python in depth, second half (asyncio).

**Read:** Kaggle Geospatial Analysis; Molnar, Interpretable ML ch 17 and 18; FPP ch 14 and 15; Géron ch 9 to 11 and 13; Huyen ch 7; Introduction to PostGIS workshop; Docker getting-started workshop. **Metro:** FastAPI tutorial (reading); OWASP API Security Top 10.

---

## Stage 5: Ship it (May, aim to finish by mid-May)

End-semester exams are likely in late May.

**Steps**

- [ ] 5.1 Hourly job on the HP: ingest, predict, write the forecast files described in `UI.md` section 3. **Who: V writes predict, AI writes publish**
- [ ] 5.2 Static site per `UI.md`: map, location panel, sources, about. **Who: site-builder in a second worktree; V reviews and explains back** (needs 5.9 first)
- [ ] 5.3 GitHub Actions on every PR: ruff, mypy, pytest, Pandera check on a sample file, small model smoke test; protect `main`. **Who: V, AI guides** (practice for skill 9)
- [ ] 5.4 On merge: build the Docker image and publish the site to GitHub Pages. **Who: V+AI**
- [ ] 5.5 Expose the API through a Cloudflare Tunnel (a named tunnel in a free account for launch; quick tunnels for testing only). Compare with Render's free tier. **Who: V, AI guides**
- [ ] 5.6 Server hardening: SSH keys only, firewall, automatic security updates. **Who: V, AI guides**
- [ ] 5.7 Nightly restic backups of raw data and the database to HP 2 or an external disk; test a restore. **Who: V**
- [ ] 5.8 Load-test the API with Locust; add caching where it slows down. **Who: V+AI**
- [ ] 5.9 Add `site-builder` to `.claude/agents/`; set up the `stage5/site` worktree (`SUBAGENTS.md` section 5). Do this first in Stage 5. **Who: V, AI guides**

**Milestone (done-check):** a public URL that updates every hour, a green CI badge, a PR that breaks a test turns red and can't merge, and the site works with the API switched off.

**Habits that start now:** CI on every push, nothing merges on red; SSH keys, firewall and updates on the server.

**Skills to learn**

- [ ] 9 CI/CD with GitHub Actions. *You know it when:* you break a test on purpose, the PR turns red and can't merge, and you can say from the log exactly why.
- [ ] 12 Cloud deployment and networking. *You know it when:* you can draw one visitor's request from their browser to your laptop and say where it breaks in a power cut.
- [ ] 14 Reliability habits. *You know it when:* on a wiped machine you restore the data and database, the forecaster runs again, and you know your API's limit in requests per second.

**Read:** MLOps Zoomcamp modules 4 and 6; Docker getting-started guide. **Metro:** The Twelve-Factor App; Google SRE book, Monitoring Distributed Systems.

---

## Stage 6: Monitor, retrain, tell the story (June and July)

**Steps**

- [ ] 6.1 Log every forecast; score it when the real reading arrives 72 hours later. **Who: V** **Agents:** data-auditor
- [ ] 6.2 Accuracy page on the site (`UI.md` 4.4). **Who: site-builder writes the page, V writes the scoring**
- [ ] 6.3 Alerts when a week's error passes a limit or a station goes silent. **Who: V+AI**
- [ ] 6.4 Model registry: register every weekly model, a champion alias on the live one. **Who: V**
- [ ] 6.5 Weekly retrain; promote only if it beats the champion on the last four weeks; keep the old one for rollback. **Who: V** **Agents:** data-auditor
- [ ] 6.6 Weekly drift report (Evidently) on wind, fire counts and PM2.5 against training data; alert when drift and error rise together. **Who: V**
- [ ] 6.7 Fallback to CAMS when inputs fail; the site shows the fallback banner. **Who: V+AI**
- [ ] 6.8 Prometheus metrics from the API (requests, latency, forecast age) and a Grafana dashboard beside live accuracy. **Who: V+AI**
- [ ] 6.9 Model card in `docs/model_card.md`. **Who: V**
- [ ] 6.10 README: architecture diagram, how to run, backtest table against baselines, known limits. **Who: V, AI reviews**
- [ ] 6.11 Write-up (blog post or short report) on what you learned about Delhi's air. **Who: V**
- [ ] 6.12 A 3-minute demo video. **Who: V**
- [ ] 6.13 CV bullets filled in with real numbers. **Who: V**

**Milestone (done-check):** two weeks running with no hands, a public accuracy page, a model card, a write-up, and rolling back to last week's model takes one command.

**Habits that start now:** a new model goes live only if it beats the current one, with rollback.

**Skills to learn**

- [ ] 11 Model registry, drift and retraining. *You know it when:* you roll back to last week's model with one command and the site serves it within the hour.
- [ ] 13 Logging, monitoring and alerting, second half (Prometheus, Grafana). *You know it when:* you unplug the HP's network for an hour, an alert reaches you before you notice, and the dashboard shows exactly when data stopped.

**Read:** Huyen ch 8 to 11; MLOps Zoomcamp modules 3 and 5 (module 2 was done in Stage 2).

---

## After the build (from August 2027)

- [ ] 15 Kubernetes: kind on the MacBook first, then a two-machine k3s cluster on the HPs; API with two copies, the pipeline as a CronJob, readiness checks, a zero-downtime update. *You know it when:* you switch off one laptop mid-request and the API keeps answering, and you can explain Pods, Deployments and Services without notes.
- [ ] 16 Infrastructure as code: an Ansible playbook that turns a fresh Ubuntu install into the server; optionally Cloudflare records with OpenTofu. *You know it when:* you wipe the spare HP, run one playbook, and it comes up identical to the live server.
- [ ] Oct to Nov 2027: the burning season tests the model live. Record how it did.
- Ideas for the year after: a low-cost PM2.5 sensor to fill a gap in the station map, a graph neural network across stations, Hindi health alerts, running the model on a small device.

---

## Weekly habit

A 30-minute Sunday review: what broke, what's next, and update this file.

## Session log

Newest first. One entry per working session: date (IST), stage and step, what changed (PR link), what's next, anything learned or still unclear.

- 2026-12-22: Stage 0, step 0.2 [~]: pyproject.toml (uv_build, Python 3.12, pytest dev group), src/aircast/__init__.py, smoke test, uv.lock on branch setup/package; uv sync ok, pytest 1 passed. Next: Venkatesh's one pyproject change, merge, then 0.3.
- 2026-12-22: Stage 0, step 0.1 [x]: public repo aircast-ncr created; README stub, .gitignore and .env.example merged in PR #1. Explained back why .env.example is committed (needed nudge: it documents which settings the code needs). Next: 0.2.
- 2026-12-22: Repo context files written (CLAUDE.md, USER.md, UI.md, STEPS.md, PHASES.md, SUBAGENTS.md). Next: 0.1.
