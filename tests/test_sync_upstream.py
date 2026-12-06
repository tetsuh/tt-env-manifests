import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(f"catalog_{name}", REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


sync_upstream = load("sync_upstream")
validate = load("validate")

INSTALLING = """./install.sh \\
  --smi-version=v5.1.0 \\
  --fw-version=19.9.0 \\
  --kmd-version=2.9.0 \\
  --install-container-runtime=no
"""


def upstream_release(tag, prerelease=False, digest="sha256:" + "c" * 64):
    asset = {"name": "tt-metalium.tar.gz"}
    if digest is not None:
        asset["digest"] = digest
    return {
        "tag_name": tag,
        "prerelease": prerelease,
        "draft": False,
        "published_at": "2026-12-20T01:02:03Z",
        "assets": [asset, {"name": "VERSION", "digest": "sha256:" + "d" * 64}],
    }


class FakeUpstream:
    def __init__(self, releases, installing=INSTALLING, image_digest="sha256:" + "a" * 64):
        self.releases = releases
        self.installing = installing
        self.digest = image_digest

    def release_page(self, page):
        return self.releases if page == 1 else []

    def release(self, tag):
        return next(release for release in self.releases if release["tag_name"] == tag)

    def commit_sha(self, tag):
        return "b" * 40

    def installing_md(self, commit):
        return self.installing

    def image_digest(self, image, tag):
        return self.digest


class SyncUpstreamTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "releases", self.root / "releases")
        shutil.copytree(REPO / "manifests", self.root / "manifests")
        (self.root / "docs").mkdir()
        shutil.copy(REPO / "docs" / "compatibility.md", self.root / "docs")
        shutil.copy(REPO / "README.md", self.root)
        versions, current = sync_upstream.catalog_state(self.root)
        self.newest = versions[-1]
        self.current = current[0]
        self.next = sync_upstream.format_version((self.newest[0], self.newest[1] + 1, 0))
        self.after = sync_upstream.format_version((self.newest[0], self.newest[1] + 2, 1))

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        return {
            str(path.relative_to(self.root)): path.read_bytes() for path in self.root.rglob("*") if path.is_file()
        }

    def read_release(self, name):
        return json.loads((self.root / "releases" / f"{name}.json").read_text(encoding="utf-8"))

    def test_installer_pins_are_parsed(self):
        self.assertEqual(
            sync_upstream.parse_installer_pins(INSTALLING),
            {"tt-kmd": "2.9.0", "firmware": "19.9.0", "tt-smi": "5.1.0"},
        )

    def test_installer_pins_reject_missing_conflicting_or_unpinned_values(self):
        for text in (
            INSTALLING.replace("  --fw-version=19.9.0 \\\n", ""),
            INSTALLING + "--kmd-version=2.8.0\n",
            INSTALLING.replace("v5.1.0", "latest"),
        ):
            with self.subTest(text=text):
                with self.assertRaises(sync_upstream.SyncError):
                    sync_upstream.parse_installer_pins(text)

    def test_only_newer_stable_releases_are_selected(self):
        releases = [
            upstream_release("v0.90.0-dev20270101", prerelease=True),
            upstream_release("v0.90.0-rc1"),
            upstream_release("v0.89.0", prerelease=True),
            {**upstream_release("v0.88.0"), "draft": True},
            upstream_release("v0.87.1"),
            upstream_release("v0.86.0"),
            upstream_release("v0.85.0"),
            upstream_release("0.87.2"),
        ]
        selected = sync_upstream.select_new_releases(releases, (0, 85, 0))
        self.assertEqual([version for version, _ in selected], [(0, 86, 0), (0, 87, 1)])

    def test_committed_status_text_is_generated(self):
        versions, current = sync_upstream.catalog_state(REPO)
        first, last = (sync_upstream.format_version(v) for v in (versions[0], versions[-1]))
        for path, render in (
            (REPO / "docs" / "compatibility.md", sync_upstream.compatibility_status),
            (REPO / "README.md", sync_upstream.readme_status),
        ):
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(sync_upstream.replace_status(text, render(first, last, current[0]), path.name), text)

    def test_sync_adds_new_releases_and_moves_current(self):
        upstream = FakeUpstream(
            [
                upstream_release(f"v{self.after}"),
                upstream_release("v9.9.9-dev20270101", prerelease=True),
                upstream_release(f"v{self.next}"),
                upstream_release(f"v{self.current}"),
            ]
        )
        self.assertEqual(sync_upstream.sync(self.root, upstream, "2026-12-21"), [self.next, self.after])
        self.assertEqual(validate.validate_catalog(self.root), [])

        newest = self.read_release(self.after)
        self.assertEqual(
            newest["components"],
            {"tt-metal": f"v{self.after}", "tt-kmd": "2.9.0", "firmware": "19.9.0", "tt-smi": "5.1.0"},
        )
        self.assertEqual(newest["container_components"]["tt-metalium-models"]["image_tag"], "sha256:" + "a" * 64)
        self.assertTrue(newest["description"].startswith("Current catalog-supported"))
        for name in (self.next, self.current):
            self.assertEqual(self.read_release(name)["description"], sync_upstream.description(name, False))

        compat = (self.root / "docs" / "compatibility.md").read_text(encoding="utf-8")
        self.assertEqual(compat.count(sync_upstream.CURRENT_STATUS), 1)
        entry = compat.split(f"### tt-metal v{self.after} ")[1]
        self.assertIn(sync_upstream.CURRENT_STATUS, entry)
        self.assertIn("published 2026-12-20", entry)
        self.assertIn("`" + "c" * 64 + "`", entry)
        self.assertIn("b" * 40, entry)
        self.assertIn("On 2026-12-21", entry)
        self.assertLess(compat.index(f"### tt-metal v{self.next} "), compat.index(f"### tt-metal v{self.after} "))
        self.assertLess(compat.index(f"### tt-metal v{self.after} "), compat.index(sync_upstream.STATUS_BEGIN))
        self.assertIn(f"through `v{self.after}`. `v{self.after}` is the", " ".join(compat.split()))
        readme = " ".join((self.root / "README.md").read_text(encoding="utf-8").split())
        self.assertIn(f"Release `v{self.after}` is the designated current supported release", readme)

        before = self.snapshot()
        self.assertEqual(sync_upstream.sync(self.root, upstream, "2026-12-22"), [])
        self.assertEqual(self.snapshot(), before)

    def test_sync_can_keep_the_current_designation(self):
        upstream = FakeUpstream([upstream_release(f"v{self.next}")])
        self.assertEqual(sync_upstream.sync(self.root, upstream, "2026-12-21", set_current=False), [self.next])
        self.assertEqual(validate.validate_catalog(self.root), [])
        self.assertEqual(sync_upstream.catalog_state(self.root)[1], [self.current])
        compat = " ".join((self.root / "docs" / "compatibility.md").read_text(encoding="utf-8").split())
        self.assertIn(f"through `v{self.next}`. `v{self.current}` is the", compat)

    def test_sync_writes_nothing_when_upstream_evidence_is_incomplete(self):
        good = upstream_release(f"v{self.next}")
        cases = {
            "archive checksum": FakeUpstream([upstream_release(f"v{self.after}", digest=None), good]),
            "installer pins": FakeUpstream([good], installing="no installer call"),
            "mutable image reference": FakeUpstream([good], image_digest="latest"),
            "missing image": FakeUpstream([good], image_digest=""),
        }
        before = self.snapshot()
        for name, upstream in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(sync_upstream.SyncError):
                    sync_upstream.sync(self.root, upstream, "2026-12-21")
                self.assertEqual(self.snapshot(), before)

    def test_verify_reports_differences_from_upstream(self):
        release = upstream_release(f"v{self.current}")
        committed = self.read_release(self.current)
        digest = committed["container_components"]["tt-metalium-ubuntu24"]["image_tag"]
        pins = committed["components"]
        installing = (
            f"--smi-version=v{pins['tt-smi']} --fw-version={pins['firmware']} --kmd-version={pins['tt-kmd']} "
        )
        problems = sync_upstream.verify(self.root, FakeUpstream([release], installing, digest), self.current)
        self.assertEqual(len(problems), 2, problems)
        self.assertTrue(any("container_components differs" in problem for problem in problems))
        self.assertTrue(any("archive SHA-256" in problem for problem in problems))


if __name__ == "__main__":
    unittest.main()
