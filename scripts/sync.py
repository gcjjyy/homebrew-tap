"""Verify the pinned or latest stable release of one cask. Never edit another cask."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


CASKS = Path(__file__).resolve().parents[1] / "Casks"
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = rf"{NUMBER}\.{NUMBER}\.{NUMBER}"
VERSION_LINE = re.compile(rf'^  version "({VERSION})"$', re.M)

# Bind checksums to architecture labels, independently of their order in the release.
ASSETS = {
    "babydeer": {
        "BabyDeer_{version}_universal.dmg": re.compile(r'^  sha256 "([0-9a-f]{64})"$', re.M),
    },
    "doogie-mac": {
        "doogie-desktop-macos-arm64.zip": re.compile(r'^  sha256 arm: +"([0-9a-f]{64})",$', re.M),
        "doogie-desktop-macos-x64.zip": re.compile(r'^ +intel: +"([0-9a-f]{64})"$', re.M),
    },
}


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def asset_digest(release, filename):
    asset, = [a for a in release["assets"] if a["name"] == filename]
    digest = asset["digest"]
    if not digest or not re.fullmatch("sha256:[0-9a-f]{64}", digest):
        raise ValueError(f"{filename} has no SHA-256 digest")
    return digest.removeprefix("sha256:")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(repo, release, digests):
    tag = release["tag_name"]
    manifest = asset_digest(release, "SHA256SUMS")
    with TemporaryDirectory() as tmp:
        patterns = [arg for name in digests for arg in ("--pattern", name)]
        gh("release", "download", tag, "--repo", repo, "--dir", tmp,
           "--pattern", "SHA256SUMS", *patterns)
        checksums = Path(tmp, "SHA256SUMS")
        if sha256(checksums) != manifest:
            raise ValueError("SHA256SUMS does not match its release digest")
        lines = checksums.read_text().splitlines()
        for filename, digest in digests.items():
            entries = [line for line in lines if line.endswith("  " + filename)]
            if sha256(Path(tmp, filename)) != digest or entries != [f"{digest}  {filename}"]:
                raise ValueError(f"{filename}, release digest and SHA256SUMS must agree")

        # Baby Deer publishes a GitHub build attestation. Doogie Launcher does not.
        if repo == "gcjjyy/babydeer":
            filename, = digests
            commit = gh("api", f"repos/{repo}/commits/{tag}", "--jq", ".sha").strip()
            if not re.fullmatch("[0-9a-f]{40}", commit):
                raise ValueError("Missing source commit")
            gh("attestation", "verify", str(Path(tmp, filename)), "--repo", repo,
               "--signer-workflow", f"{repo}/.github/workflows/release.yml",
               "--source-ref", f"refs/tags/{tag}", "--source-digest", commit,
               "--deny-self-hosted-runners")


def sync(cask, check=False):
    assets = ASSETS[cask.stem]
    repo = f"gcjjyy/{cask.stem}"
    original = cask.read_text()
    # Destructuring rejects missing and duplicate fields.
    current, = VERSION_LINE.findall(original)
    endpoint = f"tags/v{current}" if check else "latest"
    release = json.loads(gh("api", f"repos/{repo}/releases/{endpoint}"))
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch("v" + VERSION, tag):
        raise ValueError("Expected a published stable release")

    version = tag[1:]
    if check and version != current:
        raise ValueError("Release does not match the cask")
    if tuple(map(int, version.split("."))) < tuple(map(int, current.split("."))):
        raise ValueError("Refusing a downgrade")

    updated = VERSION_LINE.sub(f'  version "{version}"', original)
    digests = {}
    for template, pattern in assets.items():
        filename = template.format(version=version)
        digest = asset_digest(release, filename)
        match, = pattern.finditer(updated)
        if version == current and match.group(1) != digest:
            raise ValueError(f"{filename} changed without a new version")
        updated = updated[:match.start(1)] + digest + updated[match.end(1):]
        digests[filename] = digest
    if version == current and not check:
        return None

    verify(repo, release, digests)
    if check:
        return None
    cask.write_text(updated)
    return version


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cask", choices=ASSETS)
    parser.add_argument("--check", action="store_true", help="verify the current cask only")
    args = parser.parse_args()
    result = sync(CASKS / f"{args.cask}.rb", args.check)
    if result:
        print(f"Updated {args.cask} to {result}")
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                print(f"version={result}", file=output)
