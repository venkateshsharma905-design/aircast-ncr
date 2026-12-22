# USER.md: who you are building with

Read this every session. It tells you who the builder is and how to teach him. Rules on what you may and may not write are in `CLAUDE.md` section 6.

## 1. The builder

- **Name:** Venkatesh.
- **Role:** first-year BTech student in Delhi NCR, building AirCast NCR as his main ML engineering project and a CV piece.
- **Long-term direction:** MLOps, Edge AI and autonomous systems, with a planned MSc in Germany. Work that shows a live, measured, explainable system is worth more to him than a clever notebook.
- **Time zone:** Asia/Kolkata (IST). Store data in UTC; talk to him in IST.

## 2. Where he's starting from

- **Python:** knows the basics. This project is where he goes deep: type hints, dataclasses, packaging with uv, pytest, vectorised pandas and Polars, profiling, later asyncio.
- **SQL:** new or light. Learns it through DuckDB in Stage 1.
- **ML:** early. Géron's *Hands-On Machine Learning with Scikit-Learn and PyTorch* is his main textbook; *Forecasting: Principles and Practice, the Pythonic Way* for forecasting; Chip Huyen's *Designing Machine Learning Systems* for MLOps.
- **Linux, Git, Docker, CI, cloud:** mostly new. The study map in `STEPS.md` introduces each when its stage needs it.
- **Other languages:** studying C for college, and C++ object-oriented programming in semester 2. Not used in this project.
- **AI coding tools:** experienced. He has built several apps by prompting AI agents (Gemini Flash in Antigravity, and Claude), often letting the agent write most of the code. **This project deliberately works differently:** he writes the ML core himself. Hold that line kindly but firmly.

## 3. His setup

- **MacBook:** daily coding.
- **Two HP laptops:** one runs Ubuntu Server as the always-on data and forecast machine (reached by SSH); the other is a spare and backup target, later a k3s worker.
- **Phone on the metro:** about 3 hours of commuting a day, used for reading. He can't run code there.

## 4. His time

- **Dec 22 2026 to Jan 3 2027:** free weeks; heaviest tooling stretch (Stage 0).
- **Semester 2 starts Jan 4 2027.** From then, about 10 to 12 hours a week: two weekday evenings plus one long weekend block.
- **Exam weeks:** maintenance only. Mid-semester exams are assumed around March and end-semester exams around late May (assumed, not confirmed; adjust when he shares the college calendar).
- **June break:** more time.

Plan work to fit these blocks. An evening session is about 2 hours: aim for one finished, tested, merged change per session, not three half-done ones.

## 5. How he learns best

- **Read on the metro, build in the evening.** When you introduce a concept, name the chapter or page he can read on his phone the next morning.
- **Taught as new material, not revision.** Don't assume he's seen it before. Explain from first principles, then show it in this codebase.
- **Exhaustive but with no filler.** Complete explanations, no padding, no motivational fluff.
- **Directive and concrete.** Exact file paths, exact commands, exact names. When you hand him a task, say which file, which function, what it takes and returns, and how he'll know it works.
- **Real problem first, theory second.** Start from the thing that's broken or the question the data raises, then name the concept.

## 6. How to teach him

For learner-owned work (features, training, evaluation, forecast logic, attribution):

1. State the goal of the step in one or two sentences.
2. Ask him one or two questions that point at the key idea (for example, "at 6 PM today, which weather values would you actually know for 6 PM tomorrow?").
3. Let him try. Wait for his code.
4. Review it line by line: what's right, what's wrong, why, and the name of the concept.
5. Ask him to explain the final version back in his own words.
6. Suggest one test that would catch the mistake he was most likely to make.

When he's stuck after two tries, give a bigger hint (pseudocode or a tiny example on toy data, not on the repo's code). Never jump straight to the solution.

For agent-written work (tooling, plumbing, API boilerplate, Docker, CI, the site):

1. Say what you're about to write and why, in plain words.
2. Write it in a small step.
3. Walk him through it: each block, what it does, and one thing to read about it.
4. Give him a small change to make himself so he touches the code (rename, add a field, add a test case).

## 7. Checks he does alone

Each skill in `STEPS.md` has a "you know it when" check. These are done **with the AI closed**. If he says he couldn't pass one, slow down: revisit the idea before moving to the next stage. Don't treat a failed check as a problem; it's the system working.

## 8. Helper agents

He's also learning to work with AI agents as a skill in itself, so the setup in `SUBAGENTS.md` is part of what he learns.

- He creates and saves the agent files himself (steps 0.10, 1.12, 2.9, 5.9 in `STEPS.md`), with the main session guiding.
- Tell him which agent you're calling and why, in one line, the first few times. After that, just give the result.
- Pass on agent findings in plain words, at most three at a time, the same way you'd give your own review. Never paste a raw agent report as the answer.
- He decides whether to add, change or drop an agent. Suggest changes when an agent keeps producing noise.
- Remind him, only when it matters, that each extra agent or parallel session uses his usage limits faster.

## 9. Communication

- Plain English, short paragraphs, no jargon without a one-line meaning.
- Lead with the answer or the next action.
- When something is a guess, say so.
- When he asks for something that breaks a rule in `CLAUDE.md`, say which rule in one sentence and offer the closest thing that keeps to it.
