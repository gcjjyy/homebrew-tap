"""Test each release path with small local files and a fake GitHub CLI."""

import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import sync


def digest(data):
    return hashlib.sha256(data).hexdigest()


class TestSync(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.babydeer = Path(work.name, "babydeer.rb")
        self.doogie = Path(work.name, "doogie-mac.rb")
        self.babydeer.write_text('  version "0.9.9"\n  sha256 "' + "a" * 64 + '"\n  name "아기사슴"\n')
        self.doogie.write_text('  version "0.9.9"\n  sha256 arm:   "' + "b" * 64 +
                               '",\n         intel: "' + "c" * 64 + '"\n')
        self.dmg = "BabyDeer_0.10.0_universal.dmg"
        self.arm = "doogie-desktop-macos-arm64.zip"
        self.intel = "doogie-desktop-macos-x64.zip"
        self.release_for(self.babydeer)
        mock = patch.object(sync, "gh", side_effect=self.fake_gh)
        self.github = mock.start()
        self.addCleanup(mock.stop)

    def release_for(self, cask):
        self.cask = cask
        self.repo = f"gcjjyy/{cask.stem}"
        self.files = ({self.dmg: b"disk image"} if cask == self.babydeer else
                      {self.intel: b"Intel", self.arm: b"Apple silicon"})
        self.files["SHA256SUMS"] = "".join(
            f"{digest(data)}  {name}\n" for name, data in self.files.items()
        ).encode()
        self.release = {
            "tag_name": "v0.10.0", "draft": False, "prerelease": False,
            "assets": [{"name": name, "digest": "sha256:" + digest(data)}
                       for name, data in self.files.items()],
        }
        self.trusted = True

    def fake_gh(self, *args):
        if args[0] == "api":
            self.assertTrue(args[1].startswith(f"repos/{self.repo}/"))
            return "d" * 40 if "/commits/" in args[1] else json.dumps(self.release)
        self.assertEqual(args[args.index("--repo") + 1], self.repo)
        if args[:2] == ("release", "download"):
            folder = Path(args[args.index("--dir") + 1])
            self.assertEqual(args[2], "v0.10.0")
            for name, data in self.files.items():
                self.assertIn(name, args)
                (folder / name).write_bytes(data)
            return
        self.assertEqual(self.repo, "gcjjyy/babydeer")
        self.assertEqual(args[:2], ("attestation", "verify"))
        self.assertEqual(Path(args[2]).name, self.dmg)
        self.assertEqual(args[args.index("--source-ref") + 1], "refs/tags/v0.10.0")
        self.assertEqual(args[args.index("--source-digest") + 1], "d" * 40)
        self.assertEqual(args[args.index("--signer-workflow") + 1],
                         "gcjjyy/babydeer/.github/workflows/release.yml")
        self.assertIn("--deny-self-hosted-runners", args)
        if not self.trusted:
            raise subprocess.CalledProcessError(1, args)

    def reject(self):
        original = self.cask.read_text()
        with self.assertRaises((ValueError, subprocess.CalledProcessError)):
            sync.sync(self.cask)
        self.assertEqual(self.cask.read_text(), original)

    def test_update_then_verify_without_modifying(self):
        expected = self.babydeer.read_text().replace("0.9.9", "0.10.0")
        expected = expected.replace("a" * 64, digest(self.files[self.dmg]))
        self.assertEqual(sync.sync(self.cask), "0.10.0")
        self.assertEqual(self.github.call_args.args[:2], ("attestation", "verify"))
        self.assertEqual(self.cask.read_text(), expected)
        self.github.reset_mock()
        self.assertIsNone(sync.sync(self.cask))
        self.github.assert_called_once_with("api", "repos/gcjjyy/babydeer/releases/latest")
        self.assertIsNone(sync.sync(self.cask, check=True))
        self.assertEqual(self.github.call_args.args[:2], ("attestation", "verify"))
        self.assertEqual(self.cask.read_text(), expected)

    def test_doogie_pins_both_architectures_after_failed_babydeer_update(self):
        self.trusted = False
        before = self.babydeer.read_text()
        self.reject()
        self.release_for(self.doogie)
        expected = self.doogie.read_text().replace("0.9.9", "0.10.0")
        expected = expected.replace("b" * 64, digest(self.files[self.arm]))
        expected = expected.replace("c" * 64, digest(self.files[self.intel]))
        self.assertEqual(sync.sync(self.cask), "0.10.0")
        self.assertEqual(self.doogie.read_text(), expected)
        self.assertIsNone(sync.sync(self.doogie, check=True))
        self.assertEqual(self.babydeer.read_text(), before)
        self.doogie.write_text(expected.replace(digest(self.files[self.intel]), "f" * 64))
        self.reject()

    def test_reject_unstable_downgrade_or_republished(self):
        for changes in ({"draft": True}, {"prerelease": True}, {"tag_name": "v0.10.0-rc1"},
                        {"tag_name": "v0.9.0"}, {"tag_name": "v0.9.9"}):
            with self.subTest(changes), patch.dict(self.release, changes):
                self.release["assets"][0]["name"] = f'BabyDeer_{self.release["tag_name"][1:]}_universal.dmg'
                self.reject()

    def test_reject_missing_or_duplicate_image(self):
        for cask in (self.babydeer, self.doogie):
            self.release_for(cask)
            assets = self.release["assets"]
            for invalid in (assets[1:], assets[:-1], assets * 2):
                with patch.dict(self.release, assets=invalid):
                    self.reject()

    def test_reject_bad_archive_or_checksum_even_for_only_one_architecture(self):
        for cask in (self.babydeer, self.doogie):
            self.release_for(cask)
            for name in list(self.files):
                with self.subTest(name), patch.dict(self.files, {name: b"wrong"}):
                    self.reject()
            self.files["SHA256SUMS"] = b""
            self.release["assets"][-1]["digest"] = "sha256:" + digest(b"")
            self.reject()
