class Bloom < Formula
  desc "Apply shared settings across application configuration files"
  homepage "https://github.com/proudhAteR/bloom"
  version "0.3.0-alpha.1"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.3.0-alpha.1/bloom-darwin-arm64.tar.gz"
      sha256 "62e9ae9e8796b339373b3ae46d628bc94e37c6efb129936c44e14e25d902b3ef"
    end
    on_intel do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.3.0-alpha.1/bloom-darwin-x64.tar.gz"
      sha256 "6b6b6ce527ccdc5434aca6170c5002b51b1a72646ac4544e0b6ecd5387465aab"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.3.0-alpha.1/bloom-linux-arm64.tar.gz"
      sha256 "e90fcdb3068761b644a67db40dfbdc726dc226721143265643fc86ea267ac84c"
    end
    on_intel do
      url "https://github.com/proudhAteR/bloom/releases/download/v0.3.0-alpha.1/bloom-linux-x64.tar.gz"
      sha256 "97a3422e7abbef75aeba981bd28e292002e78b59ae9ccc32565304a4f0701bca"
    end
  end

  def install
    bin.install "bloom"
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
