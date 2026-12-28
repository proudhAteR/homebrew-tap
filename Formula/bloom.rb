class Bloom < Formula
  desc "Apply shared settings across application configuration files"
  homepage "https://github.com/proudhAteR/bloom"
  version "0.2.0-alpha.1"
  license "MIT"

  url "https://github.com/proudhAteR/bloom/archive/refs/tags/v0.2.0-alpha.1.tar.gz"
  sha256 "b45bde578b53d3dcc74390c5940c7b9c1065487d10046fca27beedc633471e7d"

  depends_on "bun" => :build

  def install
    system "bun", "install", "--frozen-lockfile", "--ignore-scripts"
    system "bun", "build", "--compile", "--minify", "index.ts", "--outfile", "dist/bloom"
    bin.install "dist/bloom"
  end

  test do
    assert_equal version.to_s, shell_output("#{bin}/bloom --version").strip
  end
end
