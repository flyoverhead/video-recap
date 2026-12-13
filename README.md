# video-recap

Claude Code plugin that turns raw camera footage into a short summary video. Python standard library helpers plus ffmpeg.

Status: work in progress (v0.2.0: speech, cut on pause, contact sheet, pilot render, output QA, preferences).

## Requirements

- Python 3.11+
- ffmpeg-full at `/opt/homebrew/opt/ffmpeg-full/bin` (libx265, libass)
- whisper-cpp (`whisper-cli`) and the model `~/.cache/whisper.cpp/ggml-large-v3-turbo.bin`; analysis stops with these commands when either is missing:

```bash
brew install whisper-cpp
mkdir -p ~/.cache/whisper.cpp && curl -L -o ~/.cache/whisper.cpp/ggml-large-v3-turbo.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin
```

Overrides: `VIDEO_RECAP_WHISPER_BIN`, `VIDEO_RECAP_WHISPER_MODEL`.

## Cache

Transcripts, thumbnails and scores live in `~/.cache/video-recap/<project>`; `project.py clean "<project>"` removes that folder except the render manifest (verify and `--locate` keep working), and verify runs it once you accept the final render.

## Development

```bash
python3 -m pytest -v
python3 scripts/bump_plugin.py video-recap <version>     # plugin.json, marketplace.json (entry and metadata.version) and pyproject.toml
python3 scripts/release.py check --base origin/main      # a changed plugin is bumped and has a CHANGELOG entry
```

### Releasing

Every version gets a signed, annotated tag `vX.Y.Z` and a GitHub release with the same notes. The
marketplace carries `metadata.version`, which `scripts/bump_plugin.py` keeps equal to the plugin
version; `scripts/release.py` then tags the marketplace as `vX.Y.Z` and, because it has one plugin,
reads the notes from that plugin's CHANGELOG. A pull request that changes the plugin's shipped
files (anything in `video-recap/` but `tests/`, `evals/`, `README.md` and `CHANGELOG.md`) must
bump the version and add a dated section to `video-recap/CHANGELOG.md`; the `release-check` CI job enforces it.

After the pull request merges, tag from an up-to-date `main`. Tags are signed with your GPG key, so
CI never creates them:

```bash
git switch main && git pull --ff-only
python3 scripts/release.py tag --dry-run              # tag and notes it would create
python3 scripts/release.py tag --push --release       # create, push and release
```

The tag message is `video-recap X.Y.Z` followed by the `video-recap/CHANGELOG.md` sections on
`origin/main` dated from the previous `vX.Y.Z` tag to the tagged commit's date; on the previous tag's day only the entries it did not already carry.
Tags already on `origin` are skipped, and a tag left local by a failed push is pushed by the next
`tag --push --release`, so a rerun is safe. A release that failed after its tag was pushed is created
by hand with the `gh release create <tag> --verify-tag` command the script prints. `tag` always
fetches `origin` first, `--dry-run` included; `--at <commit>` tags an older merged commit from 0.3.0
on (older commits have no `metadata.version` and would get an old-style per-plugin tag).

## Migrating from video-summary

Until 0.3.0 the plugin was called video-summary. After pulling 0.3.0:

- **Install.** The marketplace is renamed too. Remove the old one before moving or re-cloning the
  repository, then add the new one:

  ```bash
  claude plugin uninstall video-summary@video-summary
  claude plugin marketplace remove video-summary
  # move or re-clone the repository to ~/git/github/ai/video-recap, then:
  claude plugin marketplace add ~/git/github/ai/video-recap
  claude plugin install video-recap@video-recap
  ```

- **Commands.** `/video-summary:<skill>` is now `/video-recap:<skill>`.
- **Cache and preferences.** Only `~/.cache/video-recap` and `~/.config/video-recap` are used. The
  old `~/.cache/video-summary` and `~/.config/video-summary` are neither read nor moved: delete
  them. A project analysed before 0.3.0 is analysed again.
- **Environment variables.** `VIDEO_SUMMARY_CACHE_DIR` is ignored; use `VIDEO_RECAP_CACHE_DIR`.
  `VIDEO_SUMMARY_WHISPER_BIN` and `VIDEO_SUMMARY_WHISPER_MODEL` still work; rename them to
  `VIDEO_RECAP_*` when convenient.
- **Repository and tags.** The repository is `flyoverhead/video-recap`; GitHub redirects the old
  URL. Tags `video-summary--vX.Y.Z` were re-created as `vX.Y.Z`. The maintainer's one-time
  commands (repository rename, tag re-creation, release move) are in
  `docs/changes/2026-12-13-rename-video-recap/spec.md`.
