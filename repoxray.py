#!/usr/bin/env python3
"""RepoXray ID: pack a whole repo into one SubQ Savant long-context request."""
import argparse, json, os, sys, urllib.request

SKIP_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".ico", ".woff", ".woff2", ".mp4"}
PROMPT = """You are auditing an entire codebase provided below in one context.
Produce a Markdown report with: 1) Auth-path map (every entry point to privileged
actions, file:line), 2) Secret-leak candidates, 3) Risky sinks (injection, SSRF,
unsafe deserialization), 4) Dead/unreachable code, 5) Top 5 questions a human
auditor should ask first. Cite file:line for every claim. Do not invent files."""

def pack(root):
    parts, total = [], 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() in SKIP_EXT:
                continue
            path = os.path.join(dirpath, name)
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            rel = os.path.relpath(path, root)
            parts.append(f"\n===== FILE: {rel} =====\n{text}")
            total += len(text)
    return "".join(parts), total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", default="report.md")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    corpus, chars = pack(args.root)
    print(f"Packed {chars} chars (~{chars//4} tokens) from {args.root}")
    if args.dry_run:
        return
    key = os.environ.get("SUBQ_API_KEY")
    if not key:
        sys.exit("Set SUBQ_API_KEY (console.subq.ai)")
    body = json.dumps({
        "model": os.environ.get("SUBQ_MODEL", "savant"),
        "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": corpus},
        ],
    }).encode()
    req = urllib.request.Request(
        os.environ.get("SUBQ_API_URL", "https://api.subq.ai/v1/chat/completions"),
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.load(resp)
    report = data["choices"][0]["message"]["content"]
    open(args.out, "w", encoding="utf-8").write(report)
    print(f"Wrote {args.out}")

if __name__ == "__main__":
    main()
