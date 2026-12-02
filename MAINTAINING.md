# Keeping the kit current

The kit is only useful while its catalog is accurate, so check it every week.

## Weekly (automatic)

Every Monday the [Upstream updates](.github/workflows/upstream-updates.yml) workflow runs `tools/check_updates.py`. It compares every pinned item with its latest official release or commit and opens (or updates) one issue titled "Upstream updates to review". It changes nothing on its own.

You can run it any time:

```
python -I tools/check_updates.py
```
(set `GH_TOKEN` or `GITHUB_TOKEN` to avoid GitHub's 60-requests-per-hour anonymous limit)

## For each item in the issue

1. Read the release notes or commit log. Look for breaking changes, new hooks, new network calls, new permissions and license changes.
2. Re-audit the diff. The checker flags changes that touch hooks, scripts or install files ("re-audit carefully"); read those files first. `/skill-ecosystem update` walks through it.
3. Try it on one real task if the item is core: install the new version locally and use it once. Keep it if it works as described.
4. Update the pin in `tools/build_catalog.py` (`ITEMS` and `UPSTREAM`), then run `python -I tools/build_catalog.py`.
5. If the kit's combined skills drew on that project, check whether its new version teaches something worth merging into `kit-design`, `kit-build`, `kit-security` or `kit-writing`. Rewrite it in your own words and credit it in NOTICE.md.
6. Record it in CHANGELOG.md.

## Adding something new

Use `/skill-ecosystem discover <need>`, then audit it. It enters the catalog as `pack` or `optional` first, and moves to `core` only after it has proved useful in real projects. Anything that installs hundreds of skills, auto-injects context on every prompt, or needs credentials goes in `avoid`.

## Releasing

Bump the version in `plugins/starter-kit/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (they must match; `claude plugin validate .` and the `Checks` workflow both check this). Then run, in order:

1. `claude plugin validate .`
2. `gitleaks dir .`
3. The hidden-character scan on all Markdown files
4. Tag the release.
