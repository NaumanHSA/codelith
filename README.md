<p align="center">
  <img src="docs/assets/codelith-banner.svg" alt="Codelith: read a codebase once, use it many times" width="100%">
</p>

<p align="center">
  <a href="https://naumanhsa.github.io/codelith/"><img alt="Docs" src="https://img.shields.io/badge/docs-online-ff6b35?style=flat-square&logo=readthedocs&logoColor=white"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-ff6b35?style=flat-square&logo=python&logoColor=white">
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/license-Apache--2.0-ff6b35?style=flat-square"></a>
  <a href="https://github.com/NaumanHSA/codelith/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/NaumanHSA/codelith/ci.yml?branch=main&style=flat-square&label=CI&logo=githubactions&logoColor=white"></a>
  <a href="#-installing"><img alt="Install" src="https://img.shields.io/badge/install-from%20source%20%C2%B7%20Docker-18181c?style=flat-square"></a>
</p>

<p align="center">
  <a href="https://naumanhsa.github.io/codelith/how-it-works/languages/"><img alt="Languages" src="https://img.shields.io/badge/reads-Python%20%C2%B7%20TypeScript%20%C2%B7%20Go%20%C2%B7%20Java-18181c?style=flat-square"></a>
  <a href="https://naumanhsa.github.io/codelith/getting-started/models/"><img alt="Models" src="https://img.shields.io/badge/models-LM%20Studio%20%C2%B7%20Ollama%20%C2%B7%20vLLM%20%C2%B7%20OpenAI-18181c?style=flat-square"></a>
  <a href="https://naumanhsa.github.io/codelith/how-it-works/knowledge-base/"><img alt="Storage" src="https://img.shields.io/badge/storage-one%20SQLite%20file-18181c?style=flat-square"></a>
  <a href="https://naumanhsa.github.io/codelith/mcp/"><img alt="MCP" src="https://img.shields.io/badge/MCP-12%20tools-18181c?style=flat-square"></a>
</p>

<p align="center">
  <a href="https://github.com/NaumanHSA/codelith"><img alt="Stars" src="https://img.shields.io/github/stars/NaumanHSA/codelith?style=flat-square&logo=github&logoColor=white&color=3a3a43"></a>
  <a href="https://github.com/NaumanHSA/codelith/issues"><img alt="Issues" src="https://img.shields.io/github/issues/NaumanHSA/codelith?style=flat-square&logo=github&logoColor=white&color=3a3a43"></a>
  <a href="CHANGELOG.md"><img alt="Changelog" src="https://img.shields.io/badge/changelog-read-3a3a43?style=flat-square"></a>
  <img alt="Runs offline" src="https://img.shields.io/badge/runs-fully%20offline-2f9e44?style=flat-square">
</p>

<p align="center">
  <a href="https://naumanhsa.github.io/codelith/getting-started/install/"><b>Quick start</b></a> ·
  <a href="https://naumanhsa.github.io/codelith/how-it-works/analysis/">How analysis works</a> ·
  <a href="https://naumanhsa.github.io/codelith/how-it-works/knowledge-base/">The knowledge base</a> ·
  <a href="https://naumanhsa.github.io/codelith/how-it-works/chunks-and-retrieval/">Chunks &amp; retrieval</a> ·
  <a href="https://naumanhsa.github.io/codelith/how-it-works/code-graph/">The code graph</a> ·
  <a href="https://naumanhsa.github.io/codelith/apps/">The apps</a> ·
  <a href="https://naumanhsa.github.io/codelith/mcp/">MCP</a> ·
  <a href="https://naumanhsa.github.io/codelith/reference/configuration/">Configuration</a>
</p>

---

## 🧭 What this is

Your coding agent re-reads your repository from scratch every session, by grepping.

Codelith reads it **once**: every file, route, entrypoint, module boundary and
dependency. That reading becomes a **knowledge base**, pinned to the commit it was
taken from. Then it serves that reading back, to your editor over MCP, to a
question-answering app with checked citations, to a documentation writer, to a QA pass
that points at exact lines, to a guided tour for someone new, and to a diff that tells
you what moved between two commits.

**Analysis is the product. The apps are what it unlocks.**

Everything runs on your machine. The knowledge base is one SQLite file under
`~/.codelith`, and the models are whichever OpenAI-compatible endpoint you point it at
(LM Studio, Ollama, vLLM, llama.cpp, or a hosted API if you want one). There is no
database to run, no queue, no vector service, and no account anywhere.

<p align="center">
  <img src="docs/assets/architecture.svg" alt="Sources are analysed once per commit into a knowledge base, read by five apps, two checks and an MCP server." width="100%">
</p>

---

## 🚀 Quick start

### Docker: one container, one address

The image builds the studio, serves it from the API, creates the database and seeds an
account. Nothing else to install.

```bash
git clone https://github.com/NaumanHSA/codelith.git
cd codelith
docker compose up --build -d
```

Open **<http://localhost:8000>** and sign in with `admin@codelith.dev` / `admin1234`.

> ⚠️ **Your model stays on your machine.** A container's `localhost` is the container,
> so a model server running on your host is not reachable at the address that works
> everywhere else. Compose maps `host.docker.internal` for exactly this, and the studio
> says so at the field where you type a model endpoint, with a button that rewrites it
> for you. Point the tiers at `http://host.docker.internal:1234/v1` and it works.

`make docker` does the same thing and prints the address. `make docker-down` stops it;
the knowledge bases live in a named volume and survive.

### From source

Needs Python 3.11+ and, for the studio, Node ≥ 20.19.

```bash
git clone https://github.com/NaumanHSA/codelith.git
cd codelith
pip install -e ".[dev]"

python scripts/seed_dev.py     # the first account
make dev                       # API on :8000

# a second terminal
cd ui && pnpm install && pnpm dev    # studio on :5173
```

`.env` is optional. Every setting has a working default and `.env.example` documents
them. The database is a file under `~/.codelith` (or `CODELITH_HOME`), created on first
run, so there is no migrate step for a fresh install.

### From the command line

The CLI is a **client**: it talks to a running Codelith server, so start one of the
above first.

```bash
codelith login                          # remembers the token
codelith analyse .                      # or a GitHub URL, or a folder
codelith ask "how does auth work?"
codelith status                         # what has been analysed
codelith doctor                         # check the config before it fails deep
codelith mcp                            # serve the knowledge base over MCP
```

And from inside a checkout that has been read:

```bash
codelith review                         # check a change before you merge it
codelith qa --fail-on high              # run QA, and fail a CI step on what it finds
codelith watch                          # read every commit while this runs
codelith hook install                   # the same, through a git hook
codelith agents-md --write              # write AGENTS.md from the reading
```

---

## ♻️ Read once, use many times

Analysis runs once per commit SHA and takes no document type. It must not, or the apps
stop being interchangeable. Everything below reads the stored knowledge base, and
**none of them re-open the repository**. A new commit gets a new reading that keeps what
did not change, so reading every commit is cheap.

| App | What it does | What it reads |
|---|---|---|
| **Documentation** | Structured documents in Markdown, DOCX, MkDocs or Docusaurus. Document types are offered from an evidence-backed menu, so a project with no HTTP routes is never offered an API Reference | retrieval, narratives |
| **Ask the code** | Grounded question answering. Every citation is checked against the evidence actually retrieved, and one that does not resolve is stripped | retrieval, code graph |
| **What changed** | Two readings of the same repository compared: every file line by line, the commits between, routes that came and went, and which written pages now describe code that is no longer there | kept files, modules, entities, written pages |
| **Tour** | A guided walk on the knowledge graph for someone new to the code: where work comes in, one real request followed to its data, and the files where an edit hurts | code graph, flows, narratives |
| **QA** | Security, data leakage, dependencies, error handling, things that will break, performance, deployment and test gaps. Every finding has an exact line, how sure it is, what it touches and how to fix it. Can run your tests in a Docker sandbox | kept files, code graph, flows, entities |

Two checks use the same base without being apps. **Before you edit** says what a change to
a file or symbol would reach, and **Review a change** says whether the one you made fits.

Adding an app means one entry in `codelith/apps/registry.py` and one page, never a
change to analysis. That rule is a test rather than a convention:
`tests/unit/test_module_isolation.py` fails if the base imports an app, or if one app
imports another.

---

## 🔌 Use it from your editor (MCP)

Codelith has already read your repository: chunked, embedded, with an import graph,
pinned to a commit. Coding agents re-derive that by grepping, from scratch, every
session. The MCP server lets them ask instead.

```jsonc
// .mcp.json, for Claude Code, Cursor, and anything else speaking MCP
{
  "mcpServers": {
    "codelith": {
      "command": "codelith",
      "args": ["mcp"]
    }
  }
}
```

Or, in Claude Code:

```bash
claude mcp add codelith -- codelith mcp
```

The server speaks JSON-RPC on stdin and stdout, which is what an editor launches. It
writes nothing to stdout but the protocol, because a stray line of prose there is a
parse error on the client. That is why `codelith mcp` prints no banner.

Twelve tools. Call `list_codebases` first: every other one takes a `codebase_id`, and
the ids are not guessable.

| Tool | Answers |
|---|---|
| `list_codebases` | What has been analysed, with commit and size |
| **`before_edit`** | **What an edit would touch. Call this first** |
| **`review_changes`** | **Whether the change just made fits. Call this before saying you are done** |
| `search_code` | Search the source, by meaning or by name |
| `read_file` | A file as the knowledge base holds it |
| `find_callers` | Who calls a symbol. **No embedding encodes this** |
| `find_dependents` | Which files import a file |
| `blast_radius` | Everything that transitively reaches a file, with distance |
| `list_facts` | Routes, datastores, env vars, entrypoints and the rest |
| `trace_flow` | How a request travels, function by function, to the data it reads or writes |
| `how_to` | How a route, command, setting, model or test is added *here*, and how to run the code |
| `qa_findings` | What QA found and nobody dismissed, and which areas it never checked |

`before_edit` is the one that changes what this is for. The others answer questions
about a codebase; that one is called *before* changing it. Give it a path or a symbol
and it comes back with what depends on it, whether anything tests it, and what has
already been written about it:

```
codelith/llm/client.py, high risk to edit. 3 file(s) import it directly,
11 reach it within 3 hops, nothing tests it, 2 written page(s) describe it.

Breaks first (nearest first):
  1 hop(s)  codelith/agents/base.py
  2 hops(s) codelith/workflows/analysis_workflow.py
  ...

No test file reaches this. A change here is unverified by the suite.

Written pages that describe it (they will need re-writing):
  reference/llm-client, The LLM client
```

No model call and four indexed queries, which is the point: a check an agent skips
under time pressure is a check that does not exist. The failure it prevents is not a
wrong edit but a confidently narrow one, correct in the file and broken for four
callers nobody looked for.

Read-only, and local. Nothing writes, and nothing is sent anywhere Codelith does not
already talk to.

---

## 🤖 Models

Three tiers, each pointed wherever you like. The provider decides only whether an API
key is sent.

| Tier | Used for | A reasonable local choice |
|---|---|---|
| **quality** | writing, review, validation, architecture, planning, diagrams | a 7-14B instruct model |
| **fast** | classification, extraction, summarising | a 1-3B instruct model |
| **embedding** | indexing and retrieval | any embedding model |

Configure them in the studio under **Settings → Models**, or in `.env`:

```bash
MODEL_QUALITY_PROVIDER=local          # local | openai
MODEL_QUALITY=qwen/qwen3.5-9b
MODEL_QUALITY_BASE_URL=http://localhost:1234/v1
MODEL_QUALITY_CONTEXT_WINDOW=21000
# ...and the same four for MODEL_FAST_* and MODEL_EMBEDDING_*
```

**There is no embedding-width setting, and there should not be.** The width is a
property of the model, so Codelith measures it on the first call and records it on the
knowledge base along with the model name. Open a knowledge base with a different
embedding model and it refuses to read it and tells you to re-analyse, rather than
silently comparing vectors that do not mean the same thing. Any model works, and you
never have to tell it a number.

Which tier handles which task is decided in `codelith/llm/router.py`, not by the
caller.

---

## 📚 What it can read

**Languages.** Python, TypeScript/JavaScript, Go, Java. Each is one provider under
`codelith/languages/providers/`, and no language-specific code exists anywhere else, so
adding a language means adding a provider rather than touching agents or schema. Rust,
C#, Ruby, PHP, C, C++ and Kotlin are searchable, without symbols or a graph.

**Sources.** A public or private Git repository (any branch), a folder on disk, or an
uploaded zip/tarball.

**Documentation output.** Markdown, DOCX, HTML, MkDocs or Docusaurus.

---

## 🛠️ Development

```bash
make test          # full suite, about 30 seconds, starts nothing
make test-unit     # unit only
make lint          # ruff
make typecheck     # mypy

cd ui && pnpm build    # typecheck, two render checks, then the bundle
```

The integration tests use a temporary SQLite file. There are no services to bring up
for any of it.

The rules a newcomer is most likely to break, and the tests that catch them, are in
[CONTRIBUTING.md](CONTRIBUTING.md). The short version: the base may not import an app,
apps may not import each other, colours live only in `ui/src/styles/theme.css`,
language-specific code lives only in `codelith/languages/`, and database access goes
through `codelith/db/repositories/`.

---

## 📦 Installing

**From source.** The path above. This is the supported one today.

**Docker.** `docker compose up --build`, also above.

**PyPI.** Not published yet. The release workflow is built and wired to trusted
publishing; firing it is a maintainer decision, and this README will say so when it
happens rather than before.

---

## 📖 Documentation

This README is the pitch. The **[documentation site](https://naumanhsa.github.io/codelith/)**
is the mechanism: the ten stages of one analysis, every table in the knowledge base, how
source is chunked and found again, what the code graph can and cannot answer, and what
each language provider extracts.

## 🤝 Contributing

Issues and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md),
which covers the layout, the invariants enforced by tests, and how to run everything.

- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security policy](SECURITY.md). Please do not open a public issue for a vulnerability
- [Changelog](CHANGELOG.md)

## 📄 License

[Apache-2.0](LICENSE). Permissive, with an explicit patent grant, which is what a tool
that ends up inside other people's build pipelines should carry.
