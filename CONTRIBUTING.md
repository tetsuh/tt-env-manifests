# Contributing

Manifest changes use GitHub Issues and pull requests.

## Release manifests

1. Start from an upstream stable tt-metal GitHub Release.
2. Use its version without the leading `v`, for example `releases/0.75.0.json`.
3. Pin every artifact checksum and container digest to immutable values.
4. Add the upstream release URL and evidence to `docs/compatibility.md`.
5. State which validation was performed. Do not describe schema-only validation
   as installation or hardware validation.

### Syncing new upstream releases

`scripts/sync_upstream.py` performs the steps above for every stable upstream
release newer than the newest catalog entry:

```bash
python3 scripts/sync_upstream.py --check           # list missing releases
python3 scripts/sync_upstream.py                   # write manifests and docs
python3 scripts/sync_upstream.py --verify 0.83.0   # recheck a committed entry
```

It reads the upstream release API, `INSTALLING.md` at the tagged commit, and
the GHCR registry, and writes nothing if any value cannot be established. The
newest release it adds becomes the current supported release; pass
`--keep-current` to add releases as historical instead. Set `GITHUB_TOKEN` to
avoid anonymous API rate limits.

The `Sync upstream releases` workflow runs the script weekly, on Saturday at
06:17 JST (Friday 21:17 UTC), and on manual dispatch, then opens an issue and
a pull request for review. It never merges.
The generated text between the `catalog-status` markers in `README.md` and
`docs/compatibility.md` is rewritten by the script; do not edit it by hand.

## OS manifests

OS manifests are data in a deliberately restricted shell-like grammar. They
must never contain or execute shell expansions, commands, redirects, or
substitutions. See `docs/manifest-format.md` for accepted syntax.

## Checks

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```
