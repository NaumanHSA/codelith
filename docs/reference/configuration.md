# Configuration

Every setting is `pydantic-settings` in `codelith/config.py`, read from the environment
or a `.env` file. There are no hardcoded values anywhere else.

`.env` is optional: every setting has a working default, and
[`.env.example`](https://github.com/NaumanHSA/codelith/blob/main/.env.example) lists all of
them, marking where the value it suggests is not the built-in one.

!!! note "The settings page wins"
    Models configured in the studio under **Settings → Models** override what `.env`
    says. An install that has never opened that page behaves exactly as its `.env`
    describes.

## Application

| Setting | Default | Notes |
|---|---|---|
| `APP_ENV` | `development` | `development` \| `staging` \| `production` |
| `APP_SECRET_KEY` | — | Change it |
| `APP_DEBUG` | `true` | |
| `APP_HOST` / `APP_PORT` | `0.0.0.0` / `8000` | |
| `SQLALCHEMY_ECHO` | `false` | Raw SQL in the log |

## Storage

| Setting | Default | Notes |
|---|---|---|
| `CODELITH_HOME` | `~/.codelith` | Moves the database and storage together |
| `DATABASE_URL` | under `CODELITH_HOME` | Override individually |
| `STORAGE_DIR` | under `CODELITH_HOME` | Documents and exports |
| `REPO_SCRATCH_DIR` | `/tmp/repos` | Clones live here while a job reads them. `.env.example` sets `./repos` |
| `JOB_SANDBOX_BASE_DIR` | `/tmp/jobs` | Per-job traces and artefacts. `.env.example` sets `./runs` |

## Models

Four settings per tier, three tiers. See [Models](../getting-started/models.md).

```bash
MODEL_QUALITY_PROVIDER=local          # local | openai
MODEL_QUALITY=qwen/qwen3.5-9b
MODEL_QUALITY_BASE_URL=http://localhost:1234/v1
MODEL_QUALITY_CONTEXT_WINDOW=21000
```

Plus `OPENAI_API_KEY`, sent only by the `openai` provider, and the shared
`LLM_MAX_TOKENS`, `LLM_TEMPERATURE`, `LLM_STREAMING`, `EMBEDDING_BATCH_SIZE`.

There is **no** embedding-width setting, on purpose.

## Analysis

What one reading costs, and where it stops.

| Setting | Default | Notes |
|---|---|---|
| `AUTO_READ_INTERVAL_SECONDS` | `15` | How often local codebases with **Read every commit** on are checked for a new commit. `0` turns the check off |
| `ANALYSIS_MAX_SUMMARISED_MODULES` | `40` | **The one worth knowing.** Beyond it, the largest modules are summarised and the rest get no prose |
| `ANALYSIS_SUMMARY_CONCURRENCY` | `6` | Summaries in flight at once |
| `ANALYSIS_MAX_NARRATIVES` | `12` | Cross-cutting topics per reading |
| `ANALYSIS_MODULE_CONTEXT_CHARS` | `6000` | Source given to the summariser, per module |

## Composition and the site

| Setting | Default |
|---|---|
| `COMPOSITION_SECTION_CONCURRENCY` | `4` |
| `COMPOSITION_SECTION_TOKEN_BUDGET` | `6000` |
| `SITE_MAX_PAGES` | `30` |
| `SITE_MAX_PAGES_PER_JOB` | `8` |
| `SITE_MAX_SECTIONS` | `8` |

## Ask the code

| Setting | Default | Notes |
|---|---|---|
| `ASK_SCOPE_GATE` | `true` | Judge whether a question is about this repository before searching it |

Off, every question is answered from the source files least unlike it — including
"what is the capital of France". On, a question that names nothing this codebase is
made of costs one small model call, which is shown the components analysis named, the
overview it wrote, and the last few turns of the conversation. Turn it off if your
model declines real questions: a question it lets through only costs a search that
finds nothing.

## Diagrams

Off by default. Both renderers are vendored by the root `package.json`, so a job never
needs the network.

| Setting | Default |
|---|---|
| `DIAGRAMS_ENABLED` | `false` |
| `DIAGRAM_RENDER_PNG` / `DIAGRAM_RENDER_SVG` | `true` |
| `MERMAID_CLI_PATH` / `D2_NODE_PATH` | empty — found on `PATH` |

## Tracing and artefacts

`TRACING_*` controls the per-job trace, in a folder per job under `JOB_SANDBOX_BASE_DIR`; `ARTIFACTS_*` controls
whether each stage's inputs and outputs are saved beside it. Both are on by default and
are the first place to look when an answer seems wrong.

## Observability

`OTEL_ENABLED` is **off by default** — it is the one setting that would open a
connection to something you did not start. The app serves `/metrics` in Prometheus
format regardless; point your own scraper at it if you want one.

## Auth

`JWT_*` for tokens. `GOOGLE_*` and `GITHUB_*` for OAuth, both optional and empty by
default.

## QA

| Setting | Default | What it does |
|---|---|---|
| `QA_REVIEW_TARGETS` | `10` | How many functions a Thorough QA run hands to the quality model, chosen by risk. Each costs a call, and each claim that survives the quote check one more. |
| `QA_DESIGN_TARGETS` | `5` | How many functions a Run tests QA run designs tests for: suspected findings to reproduce first, then the riskiest code no test reaches. Each costs a call to write, and a failing one up to three more to judge and correct. |

## Kept source

| Setting | Default | What it does |
|---|---|---|
| `KEEP_SOURCE_READINGS` | `0` | How many readings per codebase keep their files, newest first. `0` keeps every reading's: content is stored once across readings, so a re-reading costs only what changed. A reading beyond the limit keeps everything but its files, and the content nothing uses any more is freed. |
