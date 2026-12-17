# RepoXray ID — whole-repo audit in one long-context request

Built for the Subquadratic Contextmaxxing Competition. RepoXray ID packs an entire
repository (or a folder of documents) into **one** request to **SubQ Savant** through
the SubQ API — no chunking, no RAG, no embeddings. Because Savant sees everything at
once, it can trace cross-file paths that retrieval-based tools miss: every auth route,
every place a secret can leak, every dead code path, and the five questions a human
auditor should ask first.

## How Savant is used
`repoxray.py` concatenates the target tree with file markers, then sends it with an
audit prompt to the Savant model via the SubQ API (`SUBQ_API_KEY` env var). The
long-context work — holding the whole codebase in view and reasoning across files —
is done entirely by Savant in a single request.

## Run
```bash
export SUBQ_API_KEY=...   # from console.subq.ai
python3 repoxray.py ./some-repo --out report.md
python3 repoxray.py ./some-repo --dry-run   # pack only, show token estimate
```

## Output
A Markdown report: auth-path map, secret-leak candidates, risky sinks, dead code,
and top audit questions — each with file:line references.
