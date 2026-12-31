import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from update import select_release, update

FILES = [f"bloom-{os}-{cpu}.tar.gz" for os in ("darwin", "linux") for cpu in ("arm64", "x64")]
MANIFEST = "".join(f"{n:064x}  {file}\n" for n, file in enumerate(FILES))


def release(version, binaries=True):
    assets = [dict(name=file, state="uploaded", digest=f"sha256:{n:064x}") for n, file in enumerate(FILES)]
    assets.append(dict(name="checksums.txt", state="uploaded"))
    return dict(tag_name="v" + version, draft=False, prerelease="-" in version, assets=assets if binaries else [])


class TestUpdates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "bloom.rb"

    def test_highest_version_in_each_stage(self):
        for versions, expected in [
            (["0.2.0-alpha.10", "0.2.0-alpha.2"], "0.2.0-alpha.10"),
            (["0.2.0-beta.1", "0.2.0-rc.1", "0.2.0-alpha.9"], "0.2.0-rc.1"),
            (["0.2.0-rc.1", "0.3.0-alpha.1"], "0.3.0-alpha.1"),
            (["0.2.0", "0.3.0-beta.1", "0.2.1", "0.3.0-rc.1"], "0.2.1"),
        ]:
            selected = select_release([release(v) for v in versions] + [dict(draft=True)])
            self.assertEqual(selected["tag_name"], "v" + expected)

    @patch("update.manifest", return_value=MANIFEST)
    @patch("update.source_digest", return_value="a" * 64)
    def test_source_then_binary_for_the_same_release(self, digest, manifest):
        update([release("0.2.0", False), release("0.1.0")], self.path)
        source = self.path.read_text()
        self.assertIn('depends_on "bun" => :build', source)
        self.assertIn("archive/refs/tags/v0.2.0.tar.gz", source)
        self.assertIn("a" * 64, source)
        update([release("0.2.0", False)], self.path)
        digest.assert_called_once()
        update([release("0.2.0")], self.path)
        binary = self.path.read_text()
        self.assertNotIn("depends_on", binary)
        for formula in (source, binary):
            self.assertIn('post_install_steps do\n      run "bloom", base: :bin, args: ["--version"]', formula)
            self.assertIn('def post_install\n      system bin/"bloom", "--version"', formula)
        for file in FILES:
            self.assertIn("v0.2.0/" + file, binary)
        update([release("0.2.0")], self.path)
        manifest.assert_called_once()

    @patch("update.manifest", return_value=MANIFEST)
    def test_stable_replaces_preview_and_stays_selected(self, manifest):
        update([release("0.3.0-beta.1")], self.path)
        update([release("0.2.0"), release("0.3.0-beta.1")], self.path)
        self.assertIn('version "0.2.0"', self.path.read_text())
        for releases in [[], [release("0.1.0")], [release("0.4.0-alpha.1")]]:
            update(releases, self.path)
        self.assertEqual(manifest.call_count, 2)

    def test_reject_incomplete_or_invalid_assets_without_overwriting(self):
        original = '  version "0.2.0"\n'
        self.path.write_text(original)
        for problem in ("missing", "wrong", "incomplete", "unpublished", "duplicate"):
            item = release("0.3.0")
            if problem == "missing":
                item["assets"].pop(0)
            if problem == "wrong":
                item["assets"][0]["digest"] = "sha256:" + "a"*64
            if problem == "unpublished":
                item["assets"][0]["state"] = "starter"
            data = {"incomplete": "", "duplicate": MANIFEST * 2}.get(problem, MANIFEST)
            with patch("update.manifest", return_value=data), self.assertRaises(ValueError):
                update([item], self.path)
            self.assertEqual(self.path.read_text(), original)

    def test_failed_source_download_preserves_formula(self):
        original = '  version "0.2.0"\n'
        self.path.write_text(original)
        with patch("update.source_digest", side_effect=OSError), self.assertRaises(OSError):
            update([release("0.3.0", False)], self.path)
        self.assertEqual(self.path.read_text(), original)
