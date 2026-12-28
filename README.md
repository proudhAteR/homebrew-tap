# Homebrew tap for Bloom

Install the alpha on macOS or Linux with Homebrew. Review the [formula](Formula/bloom-alpha.rb) before trusting it. If your version of Homebrew predates `brew trust`, skip that line.

```sh
brew tap proudhater/tap
brew trust --formula proudhater/tap/bloom-alpha
brew install proudhater/tap/bloom-alpha
bloom --version
```

To upgrade, run `brew update` followed by `brew upgrade proudhater/tap/bloom-alpha`. If you previously installed from source, check `command -v bloom` for another copy earlier in your PATH.

Run `brew info proudhater/tap/bloom-alpha` to see the version available from the tap and `bloom --version` to check your installed copy. Install only one channel at a time because all provide the same command.

## Maintenance

The Ubuntu workflow checks public Bloom releases every six hours. Run **Update Bloom formulae** manually in Actions for an immediate check or re-enable it there if GitHub pauses scheduled runs after inactivity. It validates all four release asset digests against the checksum file before updating the relevant formula. Alpha, beta and rc releases have separate suffixes. Stable releases use `bloom`.

Run `python3 -B -m unittest discover -s scripts` locally. With GitHub CLI authenticated, `python3 scripts/update.py` updates the working tree without committing.
