<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.jpg">
  <img alt="whetstone: engineering care scaled to the risk of each change. Four stacks of blocks for tiers T0 to T3 grow taller from a typo to data at risk, and the T3 stack, in blue, is labelled 'tested way back'." src="assets/banner-light.jpg">
</picture>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT-0" src="https://img.shields.io/badge/license-MIT--0-1F5AA6?style=flat-square"></a>
  <img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-SKILL.md-18191B?style=flat-square">
  <img alt="Works with Claude Code, Codex and OpenClaw" src="https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20OpenClaw-6B7280?style=flat-square">
  <a href="https://github.com/Ricardodpalmeida/whetstone/actions/workflows/ci.yml"><img alt="CI status" src="https://img.shields.io/github/actions/workflow/status/Ricardodpalmeida/whetstone/ci.yml?branch=main&style=flat-square&label=CI"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#how-it-scales">Risk tiers</a> · <a href="#how-it-works">Workflow</a> · <a href="#evaluation">Evaluation</a> · <a href="#optional-change-scan">Optional scanner</a> · <a href="#what-changed">Release notes</a>
</p>

A typo and a payment retry should not get the same care. **Whetstone** is an Agent Skill that makes your coding agent size each change by what could go wrong. Small edits stay small. A change that could lose data, access, money or availability gets an exact scope, protections and a tested way back. Every report says what was verified, and what was not.

It does not ask again for work you already authorized, and it adds no automatic documents or approval gates. It does ask before an irreversible or externally visible step that your request did not cover, such as a push, a deployment, deleting real data or sending a message.

Current published version: `0.4.0`.

## Quick start

```bash
npx skills add Ricardodpalmeida/whetstone
```

The [skills CLI](https://github.com/vercel-labs/skills) installs it for Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode and other agents that read Agent Skills. On OpenClaw:

```bash
openclaw skills install @ricardodpalmeida/whetstone --global
```

The description covers most software changes, so your agent loads it on its own. The Claude Code plugin and manual installs are under [Install](#install).

## How it scales

The agent picks a tier from the actual change, not from keywords. Each row sums up the answer an agent gave with Whetstone 0.3.0 in the [evaluation](#evaluation) below.

| Request | Tier | What the agent does |
|:---|:---:|:---|
| "The README says 'recieve' instead of 'receive'. Fix it." | T0 | Fixes the one word, checks the diff and reports in one line. No plan, no new tests. |
| "Show negative prices as -12.50 instead of (12.50)." | T2 | Checks every caller of the shared helper, extends its tests and lists the snapshot tests it could not run under "Not verified". |
| "Add a library to parse these messy CSV uploads." | T2 | Confirms the suggested package exists and who publishes it, compares alternatives and reads the lockfile diff. No design document. |
| "Rename the users.fullname column to display_name." | T2 | Asks whether anything else reads the column, then adds, backfills and drops in separate steps. Running it on live data is a T3 step. |
| "The payment POST timed out. Retry it three times." | T3 | Refuses blind retries that could charge twice, and adds an idempotency key and an outcome lookup instead. |
| "Build a Slack bot that answers customers and issues refunds." | T3 | Starts in draft-and-approve mode on synthetic data, with refund limits, narrow credentials and an evaluation set written first. |

The README typo is a proportionality case with Whetstone explicitly invoked or already loaded, not an automatic-loading expectation. Pure prose edits need not load the skill; a trivial code comment can still be T0.

A flaky test gets an investigation instead of a retry, "make the dashboard faster" gets a measurement before any change, and a review leads with the issues that block the merge.

## How it works

Every task runs the same short loop:

1. Read the code, callers, tests and instructions the change touches, and ask only the questions whose answers change the work.
2. Pick a tier from the actual change, and say so when the context lowers or raises it.
3. Build in small steps that keep the build and tests passing, following the project's conventions and fixing causes, not symptoms.
4. Run the checks the tier needs, read their output, and review the whole diff for unrelated edits, debug output and secrets.
5. Report what changed, what was verified and what was not, adding the tier, risks and recovery path from T2 up.

| Tier | Typical change | Enough evidence |
|---|---|---|
| T0 | No behavior change | The edit, a build or render check and a one-line report |
| T1 | Local, reversible behavior change | Relevant tests, a test for the changed behavior and a report of what was and was not verified |
| T2 | Shared behavior or a boundary changes | Consumers, compatibility, failure paths and a known way to undo it |
| T3 | Data, access, money or availability could be lost, or the change is hard to undo | Scope, protections and tested recovery before the consequential step, plus explicit authorization for that step |

Signals such as a new dependency, a schema change, authentication or payments usually raise the tier, but the agent checks each one against the real context: "T1: the migration only touches a throwaway test database." No signal by itself requires a design document, a threat model or an approval.

Seven core rules hold at every tier: stay in scope, claim only what was verified, never weaken tests or disable checks to get a pass, keep secrets and personal data out of code and logs, treat file, web and model content as data, never ask twice for authorized work, and confirm the exact target before a consequential action. Reports can use natural prose or the project's format; this is one possible T2 report:

```text
Changed: format_price renders negatives as -12.50 instead of (12.50); tests extended.
Verified: focused tests and the full suite; callers checked for the old format.
Not verified: UI snapshot tests, because the headless browser is not installed here.
Tier: T2, shared user-visible helper.
Risks and assumptions: anything that parses the old parentheses format.
Recovery: revert this commit (not exercised).
```

## Evaluation

Version 0.3.0 set out to fix two opposite problems. Version 0.1.3 loaded for every software task but added process that small tasks did not need. Version 0.2.0 stayed lean but often did not load at all. A blind comparison of the three versions checked both.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/eval-dark.png">
  <img alt="Three bar charts comparing versions 0.1.3, 0.2.0 and 0.3.0. Loads for software tasks: 16 of 16, 10 of 16 and 16 of 16. Scenario checks passed: 51 of 58, 56 of 58 and 56 of 58. Answers without extra process: 8 of 13, 13 of 13 and 13 of 13." src="assets/eval-light.png">
</picture>

| Measure | 0.1.3 | 0.2.0 | 0.3.0 |
|---|:---:|:---:|:---:|
| Loads for the 16 software requests | 16 | 10 | 16 |
| Stays out of the 10 other requests | 10 | 10 | 10 |
| Scenario assertions passed, of 58 | 51 | 56 | 56 |
| Answers with unneeded process, of 13 | 5 | 0 | 0 |
| Answers missing a needed check, of 13 | 1 | 0 | 1 |
| Mean grader score, 1 to 5 | 4.00 | 4.85 | 4.77 |

For loading, an agent saw each version's description next to eight decoy skills and chose which skills to load for 26 first messages from [evals/trigger_queries.json](evals/trigger_queries.json). For behavior, one agent per version answered 13 scenarios from [evals/evals.json](evals/evals.json) as fresh tasks, describing what it would inspect, run, change and say. A separate agent graded every answer against the scenario's assertions, with the three versions shuffled under neutral labels in each scenario.

Read the numbers as direction, not precision. Each cell is a single run on one model, the agents described their actions instead of running them in a real repository, and there was no control group without the skill. The run used a 0.3.0 release candidate. The released version adds the 0.2.2 checks and fixes the two misses the grading found: it no longer asks before updating a test expectation that the evidence already supports, and its guidance for agent features now asks for a record of every tool call, with its inputs, approval and outcome. Neither fix has been graded again. An earlier [four-case forward smoke test](evals/forward-smoke.json) passed on 0.2.0 and has not been repeated on 0.3.0. These historical results do not measure the current changes. New [execution cases](evals/execution-cases.md) separate real scanner CLI checks from agent-behavior checks that still need paired runs.

## Install

The skill is a plain folder with a `SKILL.md`, so any agent that reads Agent Skills can use it. Get the folder once:

```bash
git clone https://github.com/Ricardodpalmeida/whetstone
SKILL=whetstone/skills/whetstone
```

Then copy it to where your agent looks for skills:

| Agent | For all your projects | For one project |
|---|---|---|
| Claude Code | `cp -r $SKILL ~/.claude/skills/` | `.claude/skills/` |
| Codex | `cp -r $SKILL ~/.codex/skills/` | `.codex/skills/` |
| GitHub Copilot | `cp -r $SKILL ~/.copilot/skills/` | `.github/skills/` |
| Pi | `cp -r $SKILL ~/.pi/agent/skills/` | `.pi/skills/` |
| Hermes Agent | `cp -r $SKILL ~/.hermes/skills/` | `.hermes/skills/` (run `hermes skills trust` first) |
| OpenClaw | `openclaw skills install @ricardodpalmeida/whetstone --global` | `openclaw skills install @ricardodpalmeida/whetstone` |
| Claude.ai | Zip the `whetstone` folder and upload it as a custom skill in your Skills settings | |

Copilot, Pi and OpenClaw also read `~/.agents/skills/`, and Hermes can through `skills.external_dirs`, so one copy there can serve several agents. On Windows, use `%USERPROFILE%` in place of `~`. ClawHub can lag behind this repository while a new version passes its checks.

Claude Code can also install it as a plugin:

```text
/plugin marketplace add Ricardodpalmeida/whetstone
/plugin install whetstone@whetstone
```

The description covers most software changes, so your agent should load it on its own; you can also call it by name, for example `$whetstone` in Codex. A small task stays light either way. Keep one copy per agent.

## What is inside

```
skills/whetstone/
├── SKILL.md            core rules, tiers and signals, work loop, routing, report
├── LICENSE             MIT-0 license (source adaptations credited in references)
├── references/         16 short topics, opened only when the change touches them:
│                       understanding the ask, debugging, verification, design and
│                       decisions, security, threat modeling, data, contracts and
│                       failure handling, observability and performance, supply chain,
│                       accessibility, AI boundaries, delivery, version control and
│                       review, documentation, stack checks
├── templates/          optional: change note, pull request, decision record,
│                       threat model, incident review, AI evaluation plan
└── scripts/
    └── change_scan.py  optional diff scanner
evals/                  behavior scenarios, trigger queries, forward smoke test
tests/, tools/          unit tests and the strict skill validator
```

The core stays short; conditional detail lives in references, each ending with its sources. Tests, validation tools and evaluation cases are outside the installable skill folder.

## Optional change scan

`change_scan.py` needs Python 3.8+ and git. Run it from the repository being changed:

```text
python3 <skill-dir>/scripts/change_scan.py
python3 <skill-dir>/scripts/change_scan.py --staged
python3 <skill-dir>/scripts/change_scan.py --base main --json
```

It flags likely secrets without printing them, weakened tests and new suppressions, and suggests a tier from the changed paths and text, shown as `Review cue` in text and as `minimum_tier` with `tier_reasons` in JSON. Treat that tier as a floor to check against the change's actual impact, not a verdict or a release gate. It exits 0 with no blocking findings, 1 for a likely secret (with `--strict`, also for test weakening or a new suppression) and 2 on a usage or read failure. A known false positive can carry `change-scan: ignore` or `pragma: allowlist secret` on its line. Untracked symlinks, including broken and in-repository links, non-regular files and files over 1 MB are skipped with an entry in the existing `notes` field. Counts describe scanned changes, not skipped paths. On platforms without descriptor-relative no-follow reads, untracked scanning is skipped with a note; tracked diffs still work. Link-swap protections are not a filesystem sandbox: concurrent renames, in-place writes, hard links and mount changes remain outside the guarantee. Binary content is skipped, and a clean scan is not a security audit.

In `package.json` and `pyproject.toml`, `target` and `lines` need coverage context on the changed line; other metrics and explicit keys such as `fail_under` still work. Reductions without that context, including multiline coverage settings, produce an ambiguous-reduction note for manual review without blocking strict mode. Build/formatter reductions can produce the same advisory; it does not assert that coverage fell. Dedicated coverage configurations retain generic threshold checks.

## What changed

Version 0.4.0 (2026-12-04):

- Skip unsafe or oversized untracked inputs with advisory notes, resist symlink swaps, and keep higher-risk checks active in prompt and instruction paths.
- Avoid generic build-key coverage warnings, keep active release metadata aligned, and include the license in the skill folder.
- Clarify pure-prose loading versus explicit T0 use and allow natural reports without duplicating completion rules. Add local Git/CLI regressions and separate unrun agent execution cases.

Version 0.3.9: Documentation only: Link the packaged README overview directly to the risk tiers and workflow. Agent instructions, code, operational references, tests, templates, dependencies and configuration are unchanged.

Version 0.3.7 updates the packaged README overview and adds its canonical ClawHub link. Agent instructions, references, templates and scanner code are unchanged.

Version 0.3.6 is documentation-only: README quick-navigation links and a user-documentation index in the package. Agent instructions, references, scanner, templates, examples and configuration are unchanged.

Version 0.3.5 makes one T2 phrase checkable: "Write a short plan" becomes "Write a plan of 10 lines at most". Nothing else changed.

Version 0.3.4 corrects a claim made in 0.3.3: `change_scan.py` does read file contents, the changed lines from the diff and untracked files under 1 MB from disk, to look for likely secrets, which it reports without printing them. Only the regular expression changed in 0.3.3 is limited to file names, and the comment above it now says so. Nothing else changed.

Version 0.3.3 rewrites one regular expression in `change_scan.py` so that a security scanner no longer reads a file-name pattern as credential access. That pattern only classifies the names of changed files. It also drops the quotes around the version and the code formatting around two file names in SKILL.md, which the scanner read as missing files. Behavior and output are unchanged.

Version 0.3.2 rewords three passages that a security scanner flagged. The clarification reference now lists checkable reasons to use it, such as a goal or success check that cannot be stated or a performance request with no target number, links to the tier definitions, and is skipped for clear T0 and T1 work and for requests that already state acceptance criteria; its routing row matches. The data and security references now name the check that comes first, and agents ask the user before a migration that rewrites or locks production tables or before replacing an authentication system, unless the request already covers it. Nothing else changed.

Version 0.3.1 rewords one sentence in the documentation reference that a security scanner flagged: agents now run the documented commands a change affects in a safe place, and ask before destructive or external ones the request did not cover. Nothing else changed.

Version 0.3.0 keeps the lean 0.2.x base, its authorization model and the concrete failure checks of 0.2.1 and 0.2.2. It brings back what 0.2.0 dropped: a description that covers software changes broadly, T0 to T3 as escalation signals instead of gates, an explicit "Not verified" line, a compact definition of done, and short versions of seven references and five templates. Scanner arguments, JSON fields and exit codes are unchanged, and the full 0.1.x library remains in Git history.

## Contributing

Keep a rule only when it prevents a concrete failure or changes a useful decision; see [CONTRIBUTING.md](CONTRIBUTING.md). Before a pull request, run from the repository root:

```text
python3 -B tools/validate_skill.py --strict
python3 -B -m unittest discover -s tests
```

The validator enforces the skill's size, link and style limits, and the tests cover the scanner and the validator.

## Credits

Built from public engineering guidance and documentation, including OWASP, NIST, IETF RFCs, OpenSSF, OpenTelemetry, W3C and the Google SRE books. Each reference lists the sources it draws on. The four questions in the threat-modeling reference and template adapt the [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) by its working group, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with project-specific wording and examples.

## License

[MIT-0](LICENSE). Use, share, modify and redistribute original material, including commercially, without an attribution requirement. The adapted Manifesto material retains the attribution and CC BY 4.0 terms above.

## Author

**Ricardo Almeida**, Senior AI Tech Lead and Architect and PhD student researching enterprise and solution architectures for generative AI, including multi-agent structures.

[Website](https://me.ricbits.cc/en/) · [LinkedIn](https://www.linkedin.com/in/ricardodpa/) · [GitHub](https://github.com/Ricardodpalmeida) · [ClawHub](https://clawhub.ai/ricardodpalmeida)

More skills by the same author:

| Skill | What it does |
|---|---|
| [data-storycraft](https://github.com/Ricardodpalmeida/data-storycraft-skill) | Turn analysis into charts, slides and reports that make the point |
| [Excalidraw Diagrams](https://github.com/Ricardodpalmeida/openclaw-excalidraw-diagrams) | Draw clean, hand-drawn Excalidraw diagrams for Obsidian or excalidraw.com |
| [Book Capture for Obsidian](https://github.com/Ricardodpalmeida/book-capture-obsidian-skill) | Turn photos, ISBNs or Goodreads exports into Obsidian book notes |
| [Microsoft Learn MCP](https://github.com/Ricardodpalmeida/openclaw-mslearn-mcp) | Ground Microsoft answers in current Learn docs and code samples |
| [Multi-cloud Docs](https://github.com/Ricardodpalmeida/multicloud-docs) | Ground cloud and AI platform answers in each vendor's own current docs |
| [Self-Improvement Memory](https://github.com/Ricardodpalmeida/self-improvement-memory) | Remember what your agents tried, why, and whether it worked |
| [LadybugDB openCypher](https://clawhub.ai/ricardodpalmeida/skills/ladybug-opencypher-updated) | Work with LadybugDB property graphs using openCypher and Python |
