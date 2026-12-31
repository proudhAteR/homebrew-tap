"""Keep the single Bloom formula on the highest stable release, or prerelease until then."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen

REPO = "proudhAteR/bloom"
BASE = f"https://github.com/{REPO}"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-(alpha|beta|rc)\.(0|[1-9][0-9]*))?")
TARGETS = {"macos": "darwin", "linux": "linux"}
ARCHES = {"arm": "arm64", "intel": "x64"}
ARCHIVES = {f"bloom-{os}-{cpu}.tar.gz" for os in TARGETS.values() for cpu in ARCHES.values()}


def priority(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError(f"Unsupported Bloom version: {version}")
    major, minor, patch, channel, counter = match.groups()
    # Stable always wins, even when a higher-numbered preview exists.
    return (channel is None, int(major), int(minor), int(patch), channel or "", int(counter or 0))


def select_release(releases):
    candidates = []
    for release in releases:
        if release["draft"]:
            continue
        tag = release["tag_name"]
        if not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
            continue
        key = priority(tag[1:])
        if key[0] == release["prerelease"]:
            raise ValueError(f"Unexpected prerelease flag for {tag}")
        candidates.append((key, release))
    return max(candidates, key=lambda pair: pair[0], default=(None, None))[1]


def source_digest(url):
    with urlopen(url, timeout=60) as response:
        return hashlib.file_digest(response, "sha256").hexdigest()


def manifest(tag):
    return subprocess.check_output(
        ["gh", "release", "download", tag, "-R", REPO, "-p", "checksums.txt", "-O", "-"], text=True
    )


def binary_urls(tag, assets):
    checksums = {}
    for line in manifest(tag).splitlines():
        digest, name = line.split()
        if name in checksums or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Invalid or duplicate checksum")
        checksums[name] = digest
    if checksums.keys() != ARCHIVES:
        raise ValueError("Expected exactly four Bloom archive checksums")
    output = ""
    for os, platform in TARGETS.items():
        output += f"\n  on_{os} do\n"
        for arch, cpu in ARCHES.items():
            name = f"bloom-{platform}-{cpu}.tar.gz"
            if assets.get(name) != "sha256:" + checksums[name]:
                raise ValueError(f"Missing asset or checksum mismatch: {name}")
            output += f'''    on_{arch} do
      url "{BASE}/releases/download/{tag}/{name}"
      sha256 "{checksums[name]}"
    end
'''
        output += "  end\n"
    return output


def render(release):
    tag = release["tag_name"]
    assets = {a["name"]: a.get("digest") for a in release["assets"] if a["state"] == "uploaded"}
    output = f'''class Bloom < Formula
  desc "Apply shared settings across application configuration files"
  homepage "{BASE}"
  version "{tag[1:]}"
  license "MIT"
'''
    if any(a["name"] in ARCHIVES or a["name"] == "checksums.txt" for a in release["assets"]):
        if not ARCHIVES.issubset(assets) or "checksums.txt" not in assets:
            raise ValueError("Incomplete binary release")
        output += binary_urls(tag, assets)
        install = '    bin.install "bloom"'
    else:
        url = f"{BASE}/archive/refs/tags/{tag}.tar.gz"
        output += f'''
  url "{url}"
  sha256 "{source_digest(url)}"

  depends_on "bun" => :build
'''
        install = '''    system "bun", "install", "--frozen-lockfile", "--ignore-scripts"
    system "bun", "build", "--compile", "--minify", "index.ts", "--outfile", "dist/bloom"
    bin.install "dist/bloom"'''
    return output + '''
  def install
''' + install + '''
  end

  # Run the installed executable once so the first user command starts promptly.
  if respond_to?(:post_install_steps)
    post_install_steps do
      run "bloom", base: :bin, args: ["--version"]
    end
  else
    def post_install
      system bin/"bloom", "--version"
    end
  end

  test do
    assert_equal version.to_s, shell_output("#{bin}/bloom --version").strip
  end
end
'''


def update(releases, path):
    selected = select_release(releases)
    if not selected:
        return
    if path.exists():
        previous = path.read_text()
        current = re.search(r'^  version "([^"]+)"$', previous, re.M)
        if not current:
            raise ValueError(f"Unexpected formula version in {path}")
        old, new = priority(current[1]), priority(selected["tag_name"][1:])
        if new < old or (new == old and not (
            'depends_on "bun"' in previous and any(a["name"] in ARCHIVES for a in selected["assets"])
        )):
            return
    content = render(selected)
    path.write_text(content)


if __name__ == "__main__":
    pages = json.loads(subprocess.check_output(
        ["gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"], text=True
    ))
    update([r for page in pages for r in page], Path("Formula/bloom.rb"))
