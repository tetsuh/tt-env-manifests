#!/usr/bin/env python3
"""Add stable upstream tt-metal releases that the catalog does not carry yet.

For every stable upstream release newer than the newest catalog entry this
writes ``releases/<version>.json``, appends provenance to
``docs/compatibility.md`` and refreshes the catalog status text in that file
and in ``README.md``. Nothing is written unless every value for every new
release could be established from upstream; values are never inferred.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_REPO = "tenstorrent/tt-metal"
ARCHIVE_ASSET = "tt-metalium.tar.gz"
RUNTIME_IMAGE = "tt-metalium-ubuntu-24.04-release-amd64"
MODELS_IMAGE = "tt-metalium-ubuntu-22.04-release-models-amd64"
INSTALLING_ANCHOR = "option-1-tt-installer-script-recommended"

VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
SHA256_RE = re.compile(r"[0-9a-f]{64}")
COMMIT_RE = re.compile(r"[0-9a-f]{40}")
PIN_VALUE_RE = re.compile(r"v?([0-9]+(?:\.[0-9]+)+)")
INSTALLER_FLAGS = {"tt-kmd": "kmd-version", "firmware": "fw-version", "tt-smi": "smi-version"}

STATUS_BEGIN = "<!-- catalog-status:begin -->"
STATUS_END = "<!-- catalog-status:end -->"
CURRENT_STATUS = "- **Status and validation:** Current catalog supported release (upstream latest at publication)."
HISTORICAL_STATUS = "- **Status and validation:** Historical."
CURRENT_PREFIX = "Current catalog-supported"

MAX_RESPONSE_BYTES = 8 * 1024 * 1024
MAX_RELEASE_PAGES = 30

Version = tuple[int, int, int]


class SyncError(RuntimeError):
    pass


def parse_version(text: str) -> Version | None:
    match = VERSION_RE.fullmatch(text)
    return (int(match[1]), int(match[2]), int(match[3])) if match else None


def format_version(version: Version) -> str:
    return ".".join(str(part) for part in version)


def _request(url: str, *, token: str | None = None, accept: str | None = None, method: str = "GET"):
    if not url.startswith("https://"):
        raise SyncError(f"refusing non-HTTPS URL {url!r}")
    request = urllib.request.Request(url, method=method, headers={"User-Agent": "tt-env-manifests-sync"})
    if accept:
        request.add_header("Accept", accept)
    if token:
        # Unredirected so a redirect to another host never receives the token.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
            if len(body) > MAX_RESPONSE_BYTES:
                raise SyncError(f"{url}: response exceeds {MAX_RESPONSE_BYTES} bytes")
            return body, response.headers
    except urllib.error.HTTPError as exc:
        raise SyncError(f"{method} {url}: HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SyncError(f"{method} {url}: {exc}") from exc


def _json(body: bytes, url: str) -> Any:
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SyncError(f"{url}: invalid JSON: {exc}") from exc


class Upstream:
    """Read-only access to the official upstream release sources."""

    def __init__(self, token: str | None = None):
        self._token = token

    def _api(self, path: str) -> Any:
        url = f"https://api.github.com/repos/{UPSTREAM_REPO}/{path}"
        body, _ = _request(url, token=self._token, accept="application/vnd.github+json")
        return _json(body, url)

    def release_page(self, page: int) -> list[dict[str, Any]]:
        value = self._api(f"releases?per_page=100&page={page}")
        if not isinstance(value, list):
            raise SyncError("upstream release list is not an array")
        return value

    def release(self, tag: str) -> dict[str, Any]:
        return self._api(f"releases/tags/{tag}")

    def commit_sha(self, tag: str) -> str:
        return self._api(f"commits/{tag}")["sha"]

    def installing_md(self, commit: str) -> str:
        url = f"https://raw.githubusercontent.com/{UPSTREAM_REPO}/{commit}/INSTALLING.md"
        body, _ = _request(url)
        return body.decode("utf-8")

    def image_digest(self, image: str, tag: str) -> str:
        repository = f"{UPSTREAM_REPO}/{image}"
        token_url = f"https://ghcr.io/token?scope=repository:{repository}:pull"
        body, _ = _request(token_url)
        registry_token = _json(body, token_url).get("token")
        if not isinstance(registry_token, str) or not registry_token:
            raise SyncError(f"{token_url}: no registry token")
        accept = ", ".join(
            (
                "application/vnd.oci.image.index.v1+json",
                "application/vnd.docker.distribution.manifest.list.v2+json",
                "application/vnd.oci.image.manifest.v1+json",
                "application/vnd.docker.distribution.manifest.v2+json",
            )
        )
        url = f"https://ghcr.io/v2/{repository}/manifests/{tag}"
        _, headers = _request(url, token=registry_token, accept=accept, method="HEAD")
        return headers.get("Docker-Content-Digest", "")


def parse_installer_pins(text: str) -> dict[str, str]:
    """Return the component versions pinned by INSTALLING.md's installer call."""
    pins = {}
    for component, flag in INSTALLER_FLAGS.items():
        values = set(re.findall(rf"--{flag}=(\S+)", text))
        if len(values) != 1:
            raise SyncError(f"INSTALLING.md must pin --{flag} exactly once, found {sorted(values)}")
        match = PIN_VALUE_RE.fullmatch(values.pop())
        if match is None:
            raise SyncError(f"INSTALLING.md --{flag} is not a plain version")
        pins[component] = match[1]
    return pins


def select_new_releases(releases: list[dict[str, Any]], newer_than: Version) -> list[tuple[Version, dict[str, Any]]]:
    selected = {}
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue
        tag = release.get("tag_name")
        version = parse_version(tag[1:]) if isinstance(tag, str) and tag.startswith("v") else None
        if version is not None and version > newer_than:
            selected[version] = release
    return sorted(selected.items())


def list_new_releases(upstream: Any, newer_than: Version) -> list[tuple[Version, dict[str, Any]]]:
    releases: list[dict[str, Any]] = []
    for page in range(1, MAX_RELEASE_PAGES + 1):
        batch = upstream.release_page(page)
        releases.extend(batch)
        # The API lists newest first; a stable release the catalog already
        # carries means everything further back is older still.
        reached_catalog = any(
            not r.get("prerelease")
            and not r.get("draft")
            and isinstance(r.get("tag_name"), str)
            and (parse_version(r["tag_name"][1:]) or (10**9,) * 3) <= newer_than
            for r in batch
        )
        if not batch or reached_catalog:
            return select_new_releases(releases, newer_than)
    raise SyncError(f"did not reach the catalog's newest release within {MAX_RELEASE_PAGES} pages")


def collect(upstream: Any, version: Version, release: dict[str, Any]) -> dict[str, Any]:
    """Gather every upstream fact for one release, failing if any is missing."""
    name = format_version(version)
    tag = "v" + name
    if release.get("tag_name") != tag or release.get("draft") or release.get("prerelease"):
        raise SyncError(f"{tag}: upstream does not list this as a stable release")
    published = str(release.get("published_at", ""))[:10]
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", published) is None:
        raise SyncError(f"{tag}: release has no publication date")
    archives = [a for a in release.get("assets", []) if a.get("name") == ARCHIVE_ASSET]
    digest = archives[0].get("digest") if len(archives) == 1 else None
    if not isinstance(digest, str) or SHA256_RE.fullmatch(digest.removeprefix("sha256:")) is None:
        raise SyncError(f"{tag}: release API reports no SHA-256 for {ARCHIVE_ASSET}")
    commit = upstream.commit_sha(tag)
    if not isinstance(commit, str) or COMMIT_RE.fullmatch(commit) is None:
        raise SyncError(f"{tag}: could not resolve the tagged commit")
    try:
        pins = parse_installer_pins(upstream.installing_md(commit))
    except SyncError as exc:
        raise SyncError(f"{tag}: {exc}") from exc
    images = {}
    for image in (RUNTIME_IMAGE, MODELS_IMAGE):
        image_digest = upstream.image_digest(image, tag)
        if not isinstance(image_digest, str) or SHA256_RE.fullmatch(image_digest.removeprefix("sha256:")) is None:
            raise SyncError(f"{tag}: registry returned no immutable digest for {image}")
        images[image] = image_digest
    return {
        "version": name,
        "published": published,
        "archive_sha256": digest.removeprefix("sha256:"),
        "commit": commit,
        "pins": pins,
        "images": images,
    }


def description(version: str, current: bool) -> str:
    kind = CURRENT_PREFIX if current else "Historical"
    return f"{kind} Tenstorrent tt-metal v{version} stack release."


def build_manifest(facts: dict[str, Any], current: bool) -> dict[str, Any]:
    registry = f"ghcr.io/{UPSTREAM_REPO}/"
    return {
        "release": facts["version"],
        "description": description(facts["version"], current),
        "components": {"tt-metal": "v" + facts["version"], **facts["pins"]},
        "system_packages": {},
        "python_packages": {},
        "git_components": {},
        "container_components": {
            "tt-metalium-ubuntu24": {"image_url": registry + RUNTIME_IMAGE, "image_tag": facts["images"][RUNTIME_IMAGE]},
            "tt-metalium": {"ref": "tt-metalium-ubuntu24"},
            "tt-metalium-models": {"image_url": registry + MODELS_IMAGE, "image_tag": facts["images"][MODELS_IMAGE]},
        },
    }


def render_entry(facts: dict[str, Any], current: bool, resolved: str) -> str:
    version, pins = facts["version"], facts["pins"]
    package = f"https://github.com/{UPSTREAM_REPO}/pkgs/container/tt-metal%2F"
    return f"""### tt-metal v{version} (`releases/{version}.json`)

- **Upstream release:** [GitHub Release](https://github.com/{UPSTREAM_REPO}/releases/tag/v{version}),
  published {facts["published"]}. The official
  [release API](https://api.github.com/repos/{UPSTREAM_REPO}/releases/tags/v{version})
  reports `{ARCHIVE_ASSET}` SHA-256
  `{facts["archive_sha256"]}`.
- **Compatibility provenance:** The exact release commit's
  [`INSTALLING.md`](https://github.com/{UPSTREAM_REPO}/blob/{facts["commit"]}/INSTALLING.md#{INSTALLING_ANCHOR})
  pins KMD `{pins["tt-kmd"]}`, firmware `{pins["firmware"]}`, and TT-SMI
  `{pins["tt-smi"]}` for the installer.
- **Container provenance:** On {resolved} the official GHCR registry resolved
  tag `v{version}` of the
  [Ubuntu 24.04 runtime]({package}{RUNTIME_IMAGE})
  to `{facts["images"][RUNTIME_IMAGE]}`
  and of the [Ubuntu 22.04 models image]({package}{MODELS_IMAGE})
  to `{facts["images"][MODELS_IMAGE]}`.
{CURRENT_STATUS if current else HISTORICAL_STATUS}
  Catalog/schema validated. No installation or hardware validation was
  performed; the package-pin limitation above applies.
"""


def _wrap(text: str) -> str:
    return textwrap.fill(" ".join(text.split()), width=79, break_long_words=False, break_on_hyphens=False)


def compatibility_status(first: str, last: str, current: str) -> str:
    return _wrap(
        f"""The catalog covers stable `v{first}` through `v{last}`. `v{current}` is the
        designated current supported release and the other entries are historical;
        `v0.75.0` was the initial catalog's current supported release. Upstream
        prereleases are not catalog entries. Changing the supported-release
        designation requires a catalog update."""
    )


def readme_status(first: str, last: str, current: str) -> str:
    return _wrap(
        f"""The catalog covers stable tt-metal releases from `v{first}` through
        `v{last}`. Release `v{current}` is the designated current supported release;
        the other entries are historical. Upstream releases newer than `v{last}`
        require a separate catalog update. The leading `v` is omitted from catalog
        release identifiers and filenames."""
    )


def replace_status(text: str, status: str, where: str, before: str = "") -> str:
    if text.count(STATUS_BEGIN) != 1 or text.count(STATUS_END) != 1:
        raise SyncError(f"{where} must contain exactly one catalog-status block")
    head, rest = text.split(STATUS_BEGIN)
    _, tail = rest.split(STATUS_END)
    return f"{head}{before}{STATUS_BEGIN}\n{status}\n{STATUS_END}{tail}"


def catalog_state(root: Path) -> tuple[list[Version], list[str]]:
    """Return the catalog's versions and the releases described as current."""
    versions, current = [], []
    for path in (root / "releases").glob("*.json"):
        version = parse_version(path.stem)
        if version is None:
            raise SyncError(f"{path.name}: not a stable release filename")
        versions.append(version)
        if json.loads(path.read_text(encoding="utf-8"))["description"].startswith(CURRENT_PREFIX):
            current.append(path.stem)
    if not versions:
        raise SyncError("the catalog has no releases to extend")
    return sorted(versions), current


def sync(root: Path, upstream: Any, today: str, set_current: bool = True) -> list[str]:
    """Add upstream releases newer than the catalog; return the versions added."""
    versions, current = catalog_state(root)
    if len(current) != 1:
        raise SyncError(f"expected exactly one current release in the catalog, found {current}")
    # Collect everything before the first write so a failure changes nothing.
    new = [collect(upstream, version, release) for version, release in list_new_releases(upstream, versions[-1])]
    if not new:
        return []
    added = [facts["version"] for facts in new]
    new_current = added[-1] if set_current else current[0]

    compat_path, readme_path = root / "docs" / "compatibility.md", root / "README.md"
    compat = compat_path.read_text(encoding="utf-8")
    old_path = root / "releases" / f"{current[0]}.json"
    old_manifest = old_path.read_text(encoding="utf-8")
    if set_current:
        if compat.count(CURRENT_STATUS) != 1:
            raise SyncError("docs/compatibility.md must mark exactly one release as current")
        compat = compat.replace(CURRENT_STATUS, HISTORICAL_STATUS)
        old, demoted = description(current[0], True), description(current[0], False)
        if old_manifest.count(json.dumps(old)) != 1:
            raise SyncError(f"{old_path.name}: unexpected current-release description")
        old_manifest = old_manifest.replace(json.dumps(old), json.dumps(demoted))
    entries = "".join(render_entry(facts, facts["version"] == new_current, today) + "\n" for facts in new)
    first = format_version(versions[0])
    compat = replace_status(
        compat, compatibility_status(first, added[-1], new_current), "docs/compatibility.md", before=entries
    )
    readme = replace_status(
        readme_path.read_text(encoding="utf-8"), readme_status(first, added[-1], new_current), "README.md"
    )

    for facts in new:
        manifest = build_manifest(facts, facts["version"] == new_current)
        with open(root / "releases" / f"{facts['version']}.json", "x", encoding="utf-8") as handle:
            handle.write(json.dumps(manifest, indent=2) + "\n")
    old_path.write_text(old_manifest, encoding="utf-8")
    compat_path.write_text(compat, encoding="utf-8")
    readme_path.write_text(readme, encoding="utf-8")
    return added


def verify(root: Path, upstream: Any, name: str) -> list[str]:
    """Compare a committed release with what upstream reports now."""
    version = parse_version(name)
    if version is None:
        raise SyncError(f"{name!r} is not a stable release version")
    facts = collect(upstream, version, upstream.release("v" + name))
    expected = build_manifest(facts, False)
    actual = json.loads((root / "releases" / f"{name}.json").read_text(encoding="utf-8"))
    problems = [
        f"{name}: {field} differs from upstream: catalog {actual.get(field)!r}, upstream {expected[field]!r}"
        for field in ("components", "container_components")
        if actual.get(field) != expected[field]
    ]
    if facts["archive_sha256"] not in (root / "docs" / "compatibility.md").read_text(encoding="utf-8"):
        problems.append(f"{name}: docs/compatibility.md does not record archive SHA-256 {facts['archive_sha256']}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="list missing stable releases without writing anything")
    mode.add_argument("--verify", metavar="VERSION", help="compare a committed release with upstream")
    parser.add_argument(
        "--keep-current", action="store_true", help="add new releases as historical; keep the current designation"
    )
    args = parser.parse_args()
    upstream = Upstream(os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    try:
        if args.verify:
            problems = verify(ROOT, upstream, args.verify)
            for problem in problems:
                print(problem, file=sys.stderr)
            if not problems:
                print(f"{args.verify} matches upstream.")
            return 1 if problems else 0
        if args.check:
            versions, _ = catalog_state(ROOT)
            added = [format_version(version) for version, _ in list_new_releases(upstream, versions[-1])]
        else:
            today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
            added = sync(ROOT, upstream, today, set_current=not args.keep_current)
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if not added:
        print("The catalog already carries every stable upstream release.")
    else:
        print(("Missing: " if args.check else "Added: ") + ", ".join(added))
    output = os.environ.get("GITHUB_OUTPUT")
    if output and not args.check:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"versions={' '.join(added)}\n")
            handle.write(f"first={added[0] if added else ''}\nlast={added[-1] if added else ''}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
