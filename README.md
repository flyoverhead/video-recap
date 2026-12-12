# video-summary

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

Overrides: `VIDEO_SUMMARY_WHISPER_BIN`, `VIDEO_SUMMARY_WHISPER_MODEL`.

## Cache

Transcripts, thumbnails and scores live in `~/.cache/video-summary/<project>`; `project.py clean "<project>"` removes that folder except the render manifest (verify and `--locate` keep working), and verify runs it once you accept the final render.

## Development

```bash
python3 -m pytest -v
python3 scripts/bump_plugin.py video-summary <version>   # plugin.json, marketplace.json and pyproject.toml together
python3 scripts/release.py check --base origin/main      # a changed plugin is bumped and has a CHANGELOG entry
```

### Releasing

Every version gets a signed, annotated tag `video-summary--vX.Y.Z` (the format `claude plugin tag`
uses) and a GitHub release with the same notes. A pull request that changes the plugin's shipped
files (anything in `video-summary/` but `tests/`, `evals/`, `README.md` and `CHANGELOG.md`) must
bump the version and add a dated section to `video-summary/CHANGELOG.md`; the `release-check` CI job enforces it.

After the pull request merges, tag from an up-to-date `main`. Tags are signed with your GPG key, so
CI never creates them:

```bash
git switch main && git pull --ff-only
python3 scripts/release.py tag --dry-run              # tag and notes it would create
python3 scripts/release.py tag --push --release       # create, push and release
```

The notes are the `video-summary/CHANGELOG.md` sections on `origin/main` dated from the previous tag
to the tagged commit's date; on the previous tag's day only the entries it did not already carry.
Tags already on `origin` are skipped, and a tag left local by a failed push is pushed by the next
`tag --push --release`, so a rerun is safe. A release that failed after its tag was pushed is created
by hand with the `gh release create <tag> --verify-tag` command the script prints. `tag` always
fetches `origin` first, `--dry-run` included; `--at <commit>` tags an older merged commit.
