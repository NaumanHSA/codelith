# Languages

## What is supported today

| Language | Provider | Extensions |
|---|---|---|
| **Python** | `python.py` | `.py`, `.pyi` |
| **TypeScript / JavaScript** | `typescript.py` | `.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`, `.mjs`, `.cjs` |
| **Go** | `go.py` | `.go` |
| **Java** | `java.py` | `.java` |

Rust, C#, Ruby, PHP, C, C++ and Kotlin are still **read**: their files are chunked on line
windows and embedded, so they are searchable and can be opened. What they do not get is
symbols, imports, calls, framework-aware facts or QA rules.

Project files — manifests, lockfiles, Docker, CI, environment files, setup guides — are
kept whatever the language.

## What a provider does

A `LanguageProvider` is the only place in the codebase that knows anything language-
specific. It answers:

- **Which files are mine**, by extension.
- **What is declared here** — every symbol with its kind, its qualified name, and its
  line span. This is what makes a chunk a whole function instead of an arbitrary
  window, and what fills `graph_symbols`.
- **What does this file import**, resolved to repository paths where it can be.
- **What calls what**, where the callee is unambiguous.
- **What framework facts are visible** — a FastAPI decorator is a route, a Gin handler
  is a route, an `os.environ` read is an env var.
- **What to skip** — `node_modules`, `__pycache__`, `vendor`, and the rest.
- **How to run it** — what a manifest says about installing, running and testing.
- **What looks wrong** — the rules [QA](../apps.md#qa) runs on this language.
- **Where a request is guarded, and where its data ends up** — the auth checks, queries,
  shells and file paths QA follows a route to.
- **What it depends on** — what is declared, what a lockfile pins, and what is imported.

Each of these has a default of "cannot say", and QA reports that as unchecked rather than
as clean. What each provider answers today:

| | Python | TypeScript / JavaScript | Go | Java |
|---|---|---|---|---|
| Symbols, imports, calls | Yes | Yes | Yes | Yes |
| Framework facts | Yes | Yes | Yes | Yes |
| How to run it | Yes | Yes | Yes | Yes |
| QA rules | On the syntax tree | On patterns | On patterns | On patterns |
| Guards and sinks | Yes | Yes | Yes | Yes |
| Declared and imported packages | Yes | Yes | Yes | — |
| Lockfile versions | Yes | Yes | — | — |
| Syntax newer than declared | Yes | — | — | — |

## The rule

!!! note "No language-specific code outside `codelith/languages/`"
    Python's `ast`, file extensions, framework idioms — all of it lives behind
    `LanguageProvider`. Agents and the knowledge base speak the neutral vocabulary in
    `codelith/languages/taxonomy.py` and `codelith/knowledge/constants.py`.

    **Adding a language means adding one provider.** Not touching agents, not touching
    the schema, not touching the apps.

This is not a style preference. It is what keeps a thirteen-kind entity vocabulary
meaningful across four languages, and what makes the fifth cheap.

## Adding one

1. Write a provider in `codelith/languages/providers/`, implementing the interface.
2. Register it.
3. Run the conformance suite. `tests/unit/languages/conformance.py` is shared across
   providers: it asks every one of them the same questions and checks the shape of the
   answers, so a new provider is held to what the existing ones already do.

There is no step four. If you find yourself editing an agent, the agent is asking for
something the provider should be answering.

## Path handling

Paths inside the knowledge base are POSIX-style and repo-relative, always.

Backslashes are normalised to forward slashes wherever a path is compared, on every
platform — not because Windows needs it, but because being wrong there is silent: one
native path slipping past a filter means a whole vendored tree gets analysed, embedded,
and paid for, with nothing to show that the filter did not fire.
