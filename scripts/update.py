"""Generate Homebrew formulae from published Bloom releases, one per channel."""
import json
from pathlib import Path
import re
import subprocess

REPO = "proudhAteR/bloom"
BASE = f"https://github.com/{REPO}"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-(alpha|beta|rc)\.(0|[1-9][0-9]*))?")
TARGETS = {"macos": "darwin", "linux": "linux"}
ARCHES = {"arm": "arm64", "intel": "x64"}


def parse(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError(f"Unsupported Bloom version: {version}")
    major, minor, patch, channel, counter = match.groups()
    return channel or "", (int(major), int(minor), int(patch), int(counter or 0))


def render(version, assets, manifest):
    channel, _ = parse(version)
    checksums = {}
    for line in manifest.splitlines():
        digest, name = line.split()
        if name in checksums or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Invalid or duplicate checksum")
        checksums[name] = digest
    if len(checksums) != 4:
        raise ValueError("Expected four checksums")
    output = f'''class Bloom{channel.capitalize()} < Formula
  desc "Apply shared settings across application configuration files"
  homepage "{BASE}"
  version "{version}"
  license "MIT"
'''
    for os, platform in TARGETS.items():
        output += f"\n  on_{os} do\n"
        for arch, cpu in ARCHES.items():
            name = f"bloom-{platform}-{cpu}.tar.gz"
            if assets.get(name) != "sha256:" + checksums[name]:
                raise ValueError(f"Missing asset or checksum mismatch: {name}")
            output += f'''    on_{arch} do
      url "{BASE}/releases/download/v{version}/{name}"
      sha256 "{checksums[name]}"
    end
'''
        output += "  end\n"
    return output + '''
  def install
    bin.install "bloom"
  end

  test do
    assert_equal version.to_s, shell_output("#{bin}/bloom --version").strip
  end
end
'''


def updates(releases, directory, fetch):
    latest = {}
    for release in releases:
        if release["draft"]:
            continue
        tag = release["tag_name"]
        if not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
            continue
        channel, key = parse(tag[1:])
        if bool(channel) != release["prerelease"]:
            raise ValueError(f"Unexpected prerelease flag for {tag}")
        if channel not in latest or key > latest[channel][0]:
            latest[channel] = key, release

    pending = {}
    for channel, (key, release) in latest.items():
        path = directory / ("bloom" + ("-" + channel if channel else "") + ".rb")
        if path.exists():
            current = re.search(r'^  version "([^"]+)"$', path.read_text(), re.M)
            if not current or parse(current[1])[0] != channel:
                raise ValueError(f"Unexpected formula version in {path}")
            if key <= parse(current[1])[1]:
                continue
        assets = {a["name"]: a.get("digest") for a in release["assets"] if a["state"] == "uploaded"}
        tag = release["tag_name"]
        pending[path] = render(tag[1:], assets, fetch(tag))
    return pending


if __name__ == "__main__":
    def gh(*args):
        return subprocess.check_output(["gh", *args], text=True)

    def manifest(tag):
        return gh("release", "download", tag, "-R", REPO, "-p", "checksums.txt", "-O", "-")

    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"))
    for path, content in updates([r for page in pages for r in page], Path("Formula"), manifest).items():
        print(f"Updating {path}")
        path.write_text(content)
