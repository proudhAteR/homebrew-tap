import tempfile
import unittest
from pathlib import Path
from update import updates

FILES = [f"bloom-{os}-{cpu}.tar.gz" for os in ("darwin", "linux") for cpu in ("arm64", "x64")]
MANIFEST = "".join(f"{n:064x}  {file}\n" for n, file in enumerate(FILES))


def release(version):
    return dict(tag_name="v" + version, draft=False, prerelease="-" in version, assets=[
        dict(name=file, state="uploaded", digest=f"sha256:{n:064x}") for n, file in enumerate(FILES)
    ])


class TestUpdates(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_channels_and_numeric_order(self):
        releases = [release(v) for v in ("0.2.0-alpha.10", "0.2.0-alpha.2", "0.2.0", "0.3.0-rc.1", "0.3.0-beta.1")]
        results = updates(releases, self.root, lambda tag: MANIFEST)
        self.assertEqual(len(results), 4)
        self.assertIn("class Bloom < Formula", results[self.root / "bloom.rb"])
        alpha = results[self.root / "bloom-alpha.rb"]
        for file in FILES:
            self.assertIn("v0.2.0-alpha.10/" + file, alpha)
        self.assertIn("class BloomRc < Formula", results[self.root / "bloom-rc.rb"])

    def test_ignore_drafts_existing_and_older_versions(self):
        (self.root / "bloom-alpha.rb").write_text('  version "0.2.0-alpha.2"')
        releases = [release("0.2.0-alpha.2"), release("0.2.0-alpha.1"), dict(draft=True)]
        self.assertEqual(updates(releases, self.root, self.fail), {})

    def test_reject_partial_or_mismatched_uploads(self):
        for problem in ("missing", "wrong", "incomplete"):
            item = release("0.3.0")
            if problem == "missing":
                item["assets"].pop()
            if problem == "wrong":
                item["assets"][0]["digest"] = "sha256:" + "a"*64
            with self.assertRaises(ValueError):
                updates([item], self.root, lambda tag: "" if problem == "incomplete" else MANIFEST)
            self.assertFalse(list(self.root.iterdir()))
