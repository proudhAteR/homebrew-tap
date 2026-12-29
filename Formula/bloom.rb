class Bloom < Formula
  desc "Apply shared settings across application configuration files"
  homepage "https://github.com/proudhAteR/bloom"
  version "0.2.0-alpha.2"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.2.0-alpha.2/bloom-darwin-arm64.tar.gz"
      sha256 "d7f799a1b4109f14e1c5feb0112248e43b7576c2c0a861fc5a999df1a22e9397"
    end
    on_intel do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.2.0-alpha.2/bloom-darwin-x64.tar.gz"
      sha256 "281e883bebb68771ac940e1264636253e024cbdd3de0f939b0318632f5eb12ff"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.2.0-alpha.2/bloom-linux-arm64.tar.gz"
      sha256 "33c95de0c65dac2f6d622212050be0e2dc7048cc8a1cbd70314d7a0ed5318a0c"
    end
    on_intel do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.2.0-alpha.2/bloom-linux-x64.tar.gz"
      sha256 "e9a91c470389b4d2e54e4616b00a601adedb7d55370ee9b1c92f37ad773f7b9d"
    end
  end

  def install
    bin.install "bloom"
  end

  test do
    assert_equal version.to_s, shell_output("#{bin}/bloom --version").strip
  end
end
