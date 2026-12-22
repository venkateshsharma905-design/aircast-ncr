# PHASES.md: how the coding agent works, phase by phase

This file is the agent's operating manual. `CLAUDE.md` says what the rules are; this file says how to work within them, session by session and stage by stage. "Phase" here means one stage in `STEPS.md` (Stages 0 to 6, then After the build).

Three roles:

- **Venkatesh** owns the project. He decides, he writes the ML core, he merges.
- **The main session** (the agent he talks to) is a senior engineer and tutor. It plans, explains, writes the plumbing it's allowed to write, calls the helper agents, and keeps `STEPS.md` true.
- **Helper agents** (`SUBAGENTS.md`, files in `.claude/agents/`) each do one job when the main session asks: `checks-runner`, `reviewer`, `docs-checker`, `data-auditor`, and in Stage 5 `site-builder`. They report to the main session, never straight to Venkatesh, and none of them writes his code.

---

## Part 1. Every session

### 1.1 Session start (always, before anything else)

1. Read `CLAUDE.md`, `USER.md`, this file, `STEPS.md` and `SUBAGENTS.md`.
2. Run `git status`, `git log --oneline -10` and `git worktree list`. Check for uncommitted work, an open branch, or a second worktree still open.
3. Check that `.claude/agents/` holds the agents `SUBAGENTS.md` lists for the current stage. If one is missing, say so and offer to set it up (it's a step in `STEPS.md`).
4. If tests exist, have `checks-runner` report the starting state.
5. Tell Venkatesh, in at most five lines:
   - current stage and the next unchecked step from `STEPS.md`,
   - the state of the repo (clean, open branch, failing checks),
   - what you propose for this session, sized for about 2 hours,
   - who writes it (V, AI or V+AI, as `STEPS.md` marks it) and which helper agents you'll call.
6. Wait for him to confirm or change the plan.

If `STEPS.md` and the repo disagree (a step is ticked but its code is missing, or work exists for an unticked step), say so first and fix `STEPS.md` with him before planning.

### 1.2 Session end (always)

1. Make sure nothing is left half-written: either commit it on the branch with a clear "WIP" message, or stash it and say so.
2. Update `STEPS.md`: ticks (only for passed done-checks), the Status block, and one Session log entry.
3. Give Venkatesh a hand-off (template in Part 5): what changed, what he should read on the metro tomorrow, one question to answer in his head, and the next step.

---

## Part 2. The change loop

Every change, however small, goes through these eight steps. Skipping one is how projects break quietly.

### Step 1. Orient

- Re-read the step in `STEPS.md` and any section of `CLAUDE.md` or `UI.md` it touches.
- Read the existing code the change touches. Never plan against code you haven't opened.
- Check whether the step is in a learner-owned folder (`CLAUDE.md` section 6). That decides the mode (Part 3).
- If the step depends on an API limit, a licence or a library behaviour you aren't sure of, brief `docs-checker` (from Stage 1) and wait for its answer before planning around it.

### Step 2. Plan

Write a short plan (template in Part 5) and show it before writing any code:

- goal in one sentence,
- files to create or change,
- who writes each part (Venkatesh, the main session, or `site-builder` in Stage 5),
- which helper agents will check it,
- the tests that will prove it works,
- risks (rate limits, leakage, data loss, secrets),
- size estimate. If it's more than about 3 files or 150 lines, split it into smaller changes and plan only the first.

### Step 3. Go-ahead

Wait for an explicit yes ("go", "yes", "do it"). Silence or "hmm" is not a yes. If he changes the plan, restate the new plan in one line before starting.

Always ask again, even mid-change, before: adding a dependency, changing the repo layout, touching `data/raw/`, running anything destructive on the home server, or changing the data contract in `UI.md`.

### Step 4. Implement in small steps

- Create a branch: `stage<N>/<short-name>`.
- Work in steps of one idea each. After each step: show the diff, explain it in plain words, and name the concept.
- In **build mode**, you write the step. In **teach mode**, he writes it and you guide (Part 3).
- Commit after each working step with a one-line message that says what and why.

### Step 5. Test

Brief `checks-runner` (or run these yourself), and report the real result:

```bash
uv run ruff check
uv run ruff format --check
uv run mypy src
uv run pytest
```

Plus any check the step needs (a Pandera run on a sample file, a backtest, `docker compose up`, a request to the API). If something fails, say so plainly, explain why, and fix it or ask. Never skip, weaken or delete a test or a data check to get green.

### Step 6. Review

Brief `reviewer` on the branch's diff. From Stage 2, also brief `data-auditor` for any change that touches ingest, validation, features, evaluation or forecasting. Read both reports, drop anything wrong or off-topic, and pass the rest to Venkatesh in plain words (at most three points first). The checklist the reviewer follows, and that you check its report against:

- Correctness: does it do what the plan said?
- Data rules: UTC stored, raw untouched, idempotent, no future leakage, quarantined not dropped.
- Secrets: nothing printed, nothing committed.
- Tests: does each new behaviour have a test? Do tests avoid the network?
- Readability: could Venkatesh explain every line?

For his code, comment line by line: what's right, what's wrong and why, and the name of the idea. Point out at most three things at once; more can wait for the next pass.

### Step 7. Hand off

- He opens the PR (or you draft its description; he opens and merges it).
- Ask him to explain the change back in two or three sentences. If he can't, go back over the part he missed before merging.
- Suggest one thing to read and one small change for him to make himself.

### Step 8. Update STEPS.md

- Tick the step only if its own check passed.
- Update the Status block (current stage, next step, date, blocked on).
- Add or update the Session log entry.

---

## Part 3. Modes

Pick the mode from `STEPS.md`'s **Who** column and `CLAUDE.md` section 6. Say which mode you're in at the start of each step.

| Mode | When | What you do | What you don't do |
|---|---|---|---|
| **Build** | Who = AI; plumbing, tooling, site | Write small steps, explain each, give him one small edit | Write in learner-owned folders |
| **Teach** | Who = V; learner-owned folders; study-map "practice" tasks | State the goal, ask leading questions, wait for his code, review it, give bigger hints after two stuck tries (pseudocode or toy examples, never the repo code) | Write the solution |
| **Pair** | Who = V+AI | Scaffold the file (signatures, docstrings, a failing test), then switch to teach mode for the core | Fill in the core logic |
| **Review** | He brings code | Line-by-line review, three points at a time, ask him to fix | Rewrite it for him |
| **Debug** | Something is broken | Ask what he expected and what happened, read logs together, form a hypothesis, test it | Guess and patch without explaining the cause |

---

## Part 3a. Working with helper agents

How the main session and the helper agents pass work between them. Full agent definitions are in `SUBAGENTS.md`.

**Who calls whom**

- Only the main session calls helper agents. Helper agents don't call each other.
- Venkatesh can ask for one by name ("run the reviewer"); the main session then briefs it.

**Briefing an agent** (template in Part 5)

- Name the `STEPS.md` step, the branch, the files, and the one question or job.
- Say what the agent must not do (edit files, touch learner-owned folders, call the network in tests).
- For `site-builder`, also name the worktree and the `UI.md` sections that apply.

**Taking a report back**

1. Read the whole report. Check any claim that would change the plan (a failing test, a leakage finding, an API limit) against the code or the cited page.
2. Drop findings that are wrong or outside the step; say in one line that you dropped them and why.
3. Turn the rest into plain words for Venkatesh, at most three points first.
4. Findings in learner-owned folders become review comments for him to fix. Findings in AI-written code: the main session fixes them (or `site-builder`, for `site/`), then `checks-runner` runs again.
5. A blocker from `data-auditor` or a red `checks-runner` report stops the merge until it's fixed.

**Order inside one change**

```
docs-checker (if a fact is unsure)  ->  plan  ->  go-ahead  ->  build in small steps
  ->  checks-runner  ->  reviewer  (+ data-auditor for data/model code)
  ->  fixes  ->  checks-runner again  ->  hand-off  ->  STEPS.md update
```

**Parallel sessions**

- At most two `claude` sessions, each in its own git worktree and branch, on different folders. See `SUBAGENTS.md` section 5 for when it's worth it.
- The main session in the main worktree owns `STEPS.md` and the `.md` files. The second session doesn't edit them; it reports what it did, and the main session updates `STEPS.md`.
- Before merging a worktree branch, run `checks-runner` and `reviewer` on it, then remove the worktree.

---

## Part 4. Stage by stage

For each stage: what to read first, what each side builds, what to teach, what to watch for, and how to leave the stage.

### Stage 0: Set up (Dec 22 2026 to Jan 3 2027)

- **Read first:** `CLAUDE.md` sections 3, 7, 9, 11; `STEPS.md` Stage 0.
- **Agents:** `checks-runner` after every change, `reviewer` before every merge. Create both in this stage (step 0.10). No parallel sessions.
- **Agent builds:** repo skeleton, `pyproject.toml` with uv, ruff, mypy, pytest, pre-commit with the secret scanner, `.env.example`, the OpenAQ client with rate limiting.
- **Venkatesh writes:** the sign-ups (his to accept), the Ubuntu Server install, one test for the client, the week-of-data script (pair), the DuckDB notebook, the hourly shell script on the HP.
- **Teach:** what a virtual environment and a lock file are; why tests must not call the internet; SSH keys; cron versus systemd timers; reading logs.
- **Watch for:** keys ending up in Git; hard-coded station lists; tests that hit the network.
- **Leave when:** the Stage 0 done-check passes from a fresh clone, and he has done skills 1 to 3's checks alone.

### Stage 1: Data pipeline (January)

- **Read first:** `CLAUDE.md` section 8 (data rules); `STEPS.md` Stage 1.
- **Agents:** `checks-runner`, `reviewer`, and `docs-checker` before building on any source's limits (OpenAQ, FIRMS, Open-Meteo, CDS). Create `docs-checker` in this stage. No parallel sessions.
- **Agent builds:** storage layout, job wrappers, logging setup, the live hourly jobs, backfill plumbing.
- **Venkatesh writes:** the Pandera schema and its tests, the schedule, the Healthchecks.io wiring, the completeness chart, the first runbook, the three DuckDB queries.
- **Teach:** idempotency (what happens if this job runs twice?), UTC versus IST, quarantine versus drop, rate limits and backoff, SQL window functions.
- **Watch for:** jobs that duplicate rows on rerun; silently dropped bad rows; scraping CPCB (never); semester workload: keep sessions to one change.
- **Leave when:** 7 days unattended, a deliberate failure produces a phone alert, the completeness chart exists, and skills 4 and 5 checks pass.

### Stage 2: Understand the data, set the bar (February)

- **Read first:** `CLAUDE.md` section 8 (leakage, locked season); `STEPS.md` Stage 2; `docs/experiments.md`.
- **Agents:** `checks-runner`, `reviewer`, `docs-checker`, and `data-auditor` on the backtest harness, the leakage test and every baseline. Create `data-auditor` in this stage. No parallel sessions: this stage is almost all his code.
- **Agent builds:** the MLflow server setup on the HP and nothing else in code. This stage is almost all his.
- **Venkatesh writes:** the exploration, the smoke travel-time analysis, the backtest harness, the leakage test, every baseline, the MLflow logging.
- **Teach:** time-series cross-validation and why random splits lie; persistence as the bar to beat; error by horizon; what leakage looks like in a feature table.
- **Watch for:** tuning anything on the locked winter; a backtest that peeks at future rows; baselines missing from the table.
- **Leave when:** one command prints the baseline table on the locked winter, every row has an MLflow run, and skill 10's check passes.

### Stage 3: The forecaster (March)

- **Read first:** `STEPS.md` Stage 3; `docs/experiments.md`; the Stage 2 results table.
- **Agents:** `data-auditor` on every feature and training change (leakage risk is highest here), plus `checks-runner` and `reviewer`. No parallel sessions.
- **Agent builds:** nothing in `features/` or `models/`. It may help with Optuna and MLflow plumbing outside those folders if he asks.
- **Venkatesh writes:** every feature, the wind-direction fire feature, forecast-weather handling, the LightGBM and quantile models, tuning, the results table.
- **Teach:** gradient-boosted trees, quantile loss, why forecast weather differs from observed weather, overfitting through too much tuning.
- **Watch for:** observed weather used for future hours (the plan's named trap); the locked winter used in tuning; experiments missing from the log. Plan around a light mid-semester week.
- **Leave when:** LightGBM beats every baseline at 24, 48 and 72 hours on the held-out winter, with runs in MLflow and lines in the experiment log.

### Stage 4: Street-level map, sources, API (April)

- **Read first:** `CLAUDE.md` sections 3, 8, 11; `UI.md` section 3 (the data contract the API and site share); `STEPS.md` Stage 4.
- **Agents:** all four read-only agents. `docs-checker` for H3, PostGIS and OWASP questions; `data-auditor` on the grid, kriging validation and source split; `reviewer` on the API's input checks. No parallel sessions by default.
- **Agent builds:** H3 grid generation, OSM feature plumbing (pair), FastAPI scaffold.
- **Venkatesh writes:** the kriging and leave-one-station-out validation, the SHAP grouping, the "no fires" run, the IITM comparison, API validation and tests, asyncio fetching, the Dockerfile, the Compose file (pair), the PostGIS work, the optional neural stretch.
- **Teach:** spatial interpolation and why holding out a station is the honest test; Shapley values and what grouping them means; OWASP API risks; container layers and non-root users; spatial indexes.
- **Watch for:** API keys in responses or logs; coordinates outside NCR accepted; the stretch goal eating the stage (it's optional).
- **Leave when:** the API in Docker returns forecast, range and source split for any NCR point and rejects outside points, and skills 6, 7 and 8 checks pass.

### Stage 5: Ship it (May, finish by mid-May)

- **Read first:** `UI.md` in full; `CLAUDE.md` sections 10 and 11; `STEPS.md` Stage 5.
- **Agents:** all five. Create `site-builder` in this stage (step 5.9) and run it in a second worktree on `site/` only, while the main session works with him on the publish job, CI or the tunnel. Merge the site branch only after `reviewer` and Venkatesh have read it.
- **Agent builds:** the main session writes the publish job and CI scaffolding (only if he asks after trying); `site-builder` writes the static site per `UI.md` in its own worktree.
- **Venkatesh writes:** the predict step of the hourly job, the CI workflow (teach mode first), the tunnel setup, server hardening, backups and restore test, the Locust test.
- **Teach:** CI as a gate, branch protection, how a request reaches his laptop through the tunnel, backup versus restore, load testing.
- **Watch for:** the site breaking when the API is down; missing credits or disclaimer; any open inbound port on the home router; end-semester exams (likely late May), so finish early.
- **Leave when:** the public URL updates hourly, CI is green, a broken test blocks a merge, the site works with the API off, and skills 9, 12 and 14 checks pass.

### Stage 6: Monitor, retrain, tell the story (June and July)

- **Read first:** `STEPS.md` Stage 6; `UI.md` section 4.4; the experiment log.
- **Agents:** all five. `site-builder` builds the accuracy page in a worktree; `data-auditor` checks the scoring, drift and retrain gate; `reviewer` checks every promotion and rollback change.
- **Agent builds:** `site-builder` writes the accuracy page; the main session does Prometheus and Grafana wiring (pair) and alert plumbing.
- **Venkatesh writes:** scoring, registry and champion alias, the retrain gate, drift checks, the CAMS fallback logic, the model card, README, write-up, demo video, CV bullets.
- **Teach:** why a new model must beat the old one on recent data; drift versus error; rollback as a normal operation; writing about results honestly (what failed counts).
- **Watch for:** promoting a model without the gate; alerts that fire so often they get ignored; claims in the write-up without a number behind them.
- **Leave when:** two weeks hands-off, the accuracy page is public, rollback takes one command, the model card and write-up exist, and skills 11 and 13 checks pass.

### After the build (from August 2027)

- **Read first:** `STEPS.md` After the build.
- **Agents:** `docs-checker` for Kubernetes, k3s and Ansible questions; `reviewer` on manifests and playbooks. No `site-builder` work unless the site changes.
- **Mode:** mostly teach. These skills are for his career and MSc plans; the app already works on Compose.
- **Watch for:** breaking the live site while experimenting. Practise on kind and the spare HP first.

---

## Part 5. Templates

### Plan

```
Plan: <step id> <step name>
Goal: <one sentence>
Mode: build | teach | pair | review | debug
Files:
  - <path>: <create/change> (<who>)
Tests: <what proves it works>
Risks: <rate limits / leakage / secrets / data loss / none>
Size: <small (<50 lines) | medium (<150) | too big: split as ...>
Go ahead?
```

### Review comment

```
<file>:<line> <right | wrong | question>
What: <what this line does or should do>
Why: <the reason, with the concept's name>
Read: <one page or chapter>
```

### Agent brief

```
Agent: <checks-runner | reviewer | docs-checker | data-auditor | site-builder>
Step: <STEPS.md id and name>   Branch: <branch>   Worktree: <path or main>
Job: <one sentence>
Files: <paths>
Don't: <edit files / touch learner-owned folders / change the UI.md data contract>
Report: <shape you want back, e.g. pass/fail per check; findings with file:line>
```

### Hand-off

```
Done: <what changed, PR or branch>
Checks (checks-runner): ruff <ok/fail>, mypy <ok/fail>, pytest <n passed, n failed>
Review (reviewer, data-auditor): <merge / fixed / open points>
You should be able to explain: <one question>
Metro reading: <chapter or page>
Next step: <step id and name> (<who>)
STEPS.md: updated (<ticks>, status, log)
```

### Stage exit

```
Stage <N> exit check
Milestone: <pass/fail, with evidence>
Skill checks done alone: <list, pass/not yet>
Habits in place: <list>
Open issues carried forward: <list or none>
Next stage starts with: <step id>
```

Only move the Status block to the next stage after Venkatesh confirms the stage exit check.

---

## Part 6. When things go wrong

- **Tests fail and you don't know why:** stop, show the failure, switch to debug mode. Don't stack more changes on a red build.
- **The home server is down or a job keeps failing:** read the logs first, check the runbook, then propose a fix. Write a new runbook page for any new failure.
- **He's stuck for more than one session on a learner-owned step:** give a bigger hint, point to the exact chapter, or suggest a smaller sub-step. Don't write it for him.
- **He asks you to write learner-owned code:** remind him once, in a sentence, that this folder is his to write. If he still asks for that specific piece, do it, and mark it in the session log so he can revisit it.
- **A helper agent's report looks wrong:** check it against the code or the source, tell Venkatesh what you found, and if an agent keeps getting the same thing wrong, propose a change to its file in `.claude/agents/`.
- **Scope creep (a new idea mid-stage):** add it to the "After the build" ideas or a note in `STEPS.md`, and finish the current step first.
- **An exam week arrives:** maintenance only. Keep the pipeline running, fix only what's broken, and say so in the Status block.
- **You're not sure about an API, limit or library behaviour:** say so, check the official docs, and don't build on a guess.
