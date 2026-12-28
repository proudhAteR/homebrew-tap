# Homebrew tap for Bloom

Install Bloom on macOS or Linux. Use the full formula name because the short name can select an unrelated cask. Review the [formula](Formula/bloom.rb) before trusting it. If your Homebrew version predates `brew trust`, skip the second command.

```sh
brew tap proudhater/tap
brew trust --formula proudhater/tap/bloom
brew install proudhater/tap/bloom
bloom --version
```

To update, run `brew update` followed by `brew upgrade proudhater/tap/bloom`. To uninstall, run `brew uninstall proudhater/tap/bloom`. If you previously installed from source, check `type -a bloom` for another copy earlier in your PATH.

Run `brew info proudhater/tap/bloom` to see the available version. Homebrew installs a prebuilt executable when available and handles build dependencies for source releases.

## Maintenance

The Ubuntu workflow checks public Bloom releases every six hours. It selects the highest stable version, using prereleases only until the first stable release. Drafts are ignored. Run **Update Bloom formula** manually in Actions to check immediately or re-enable it if GitHub pauses scheduled runs after inactivity.

The updater verifies the four binary digests against the release checksums. A release without binaries uses a checksum-pinned source archive. Incomplete or mismatched uploads stop the update and leave the published formula unchanged.

Run `python3 -B -m unittest discover -s scripts` locally. With GitHub CLI authenticated, `python3 scripts/update.py` updates the working tree without committing.
