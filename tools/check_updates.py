#!/usr/bin/env python3
"""Check every pinned upstream in catalog.json against its latest official release or commit.

Read-only: it never changes pins. Writes UPDATES.md (and --json path if given).
Run from the repo root:  python -I tools/check_updates.py [--json updates.json]
Uses GITHUB_TOKEN if set (GitHub Actions provides one); otherwise unauthenticated (60 requests/hour).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"
RISKY = re.compile(r"(^|/)(hooks?/|scripts?/|bin/|install|setup|bootstrap|package\.json|.*\.(sh|ps1|cmd|bat|exe)$)", re.I)


def get(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json",
                                                       "User-Agent": "claude-starter-kit-update-check"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def norm(v):
    return (v or "").strip().lstrip("vV")


def check(item):
    up = item["upstream"]
    repo, kind, pinned = up["repo"], up["kind"], up["pinned"]
    meta = get(f"/repos/{repo}")
    if meta is None:
        return {"status": "MISSING", "detail": "repository not found (deleted or private)"}
    out = {"repo_now": meta["full_name"], "archived": meta.get("archived", False)}
    notes = []
    if meta["full_name"].lower() != repo.lower():
        notes.append(f"moved to {meta['full_name']}")
    if out["archived"]:
        notes.append("archived upstream")
    if kind == "release":
        rel = get(f"/repos/{repo}/releases/latest")
        if rel:
            latest, when = rel["tag_name"], rel.get("published_at", "")[:10]
        else:
            tags = get(f"/repos/{repo}/tags?per_page=1") or []
            latest, when = (tags[0]["name"], "") if tags else ("(no releases)", "")
        out["latest"] = f"{latest} {when}".strip()
        if pinned is None:
            status = "UNPINNED"
        elif norm(latest) == norm(pinned):
            status = "CURRENT"
        else:
            status = "NEW RELEASE"
    else:
        head = get(f"/repos/{repo}/commits/{meta['default_branch']}")
        sha, when = head["sha"], head["commit"]["committer"]["date"][:10]
        out["latest"] = f"{sha[:8]} {when}"
        if pinned is None:
            status = "UNPINNED"
        elif sha == pinned:
            status = "CURRENT"
        else:
            cmp = get(f"/repos/{repo}/compare/{pinned}...{sha}") or {}
            ahead = cmp.get("ahead_by", "?")
            files = [f["filename"] for f in cmp.get("files", [])]
            risky = sorted({f for f in files if RISKY.search(f)})
            status = "NEW COMMITS"
            notes.append(f"{ahead} commits ahead, {len(files)} files changed")
            if risky:
                notes.append("re-audit carefully, touches: " + ", ".join(risky[:6]) + (" ..." if len(risky) > 6 else ""))
    out["status"] = status
    out["detail"] = "; ".join(notes)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="also write machine-readable results here")
    a = ap.parse_args()
    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    rows = []
    for item in cat["items"]:
        if "upstream" not in item:
            continue
        try:
            res = check(item)
        except Exception as e:  # network or rate-limit errors are reported, not fatal
            res = {"status": "ERROR", "detail": str(e)[:120], "latest": ""}
        rows.append({"name": item["name"], "tier": item["tier"], "pin": item["pin"], **res})
        print(f"{res['status']:12} {item['name']}", file=sys.stderr)
    order = {"MISSING": 0, "ERROR": 1, "NEW RELEASE": 2, "NEW COMMITS": 3, "UNPINNED": 4, "CURRENT": 5}
    rows.sort(key=lambda r: (order.get(r["status"], 9), r["name"]))
    today = dt.date.today().isoformat()
    need = [r for r in rows if r["status"] in ("NEW RELEASE", "NEW COMMITS", "MISSING")]
    md = [f"# Upstream updates ({today})", "",
          f"{len(need)} of {len(rows)} tracked items have changed since their pin. Nothing is updated automatically: "
          "for each change, read the changelog, re-audit the diff (`/skill-ecosystem update`), "
          "then update the pin in `tools/build_catalog.py`.", "",
          "| Status | Item | Tier | Pinned | Latest upstream | Notes |", "|---|---|---|---|---|---|"]
    md += [f"| {r['status']} | {r['name']} | {r['tier']} | {r['pin']} | {r.get('latest', '')} | {r.get('detail', '')} |" for r in rows]
    (ROOT / "UPDATES.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"date": today, "items": rows}, indent=2), encoding="utf-8")
    print(f"{len(need)} items need review; wrote UPDATES.md", file=sys.stderr)


if __name__ == "__main__":
    main()
