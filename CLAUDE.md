# video-recap

Claude Code plugin (marketplace root; plugin lives in `video-recap/`). Python stdlib helpers + ffmpeg.

## Commands

- Test: `python3 -m pytest -v`
- Evals: `scripts/eval.sh` (all cases, then the gate script named by `EVAL_GATE` if set; extra args such as `--case 'outcome-*'` pass through; `EVAL_MODEL` overrides sonnet)

## Constraints

- Stdlib only in plugin scripts; pytest for tests.
- Every ffmpeg/ffprobe call goes through `common.run` / `common.ffmpeg_env()` (PATH prefixed with `/opt/homebrew/opt/ffmpeg-full/bin`), including test fixtures.
- Write project outputs only via `common.write_output` (skills: `scripts/project.py write`, `moments.py merge|pick`, `lut.py set`) (whitelisted names, no overwrite without `overwrite=True`); never modify source footage under `~/Movies`.
- Caches go to `~/.cache/video-recap/<slug>` via `common.cache_dir`, never into the project folder.
- Code without comments except a non-obvious why.
- A change to the plugin's shipped files needs a version bump (`scripts/bump_plugin.py`) and a dated `video-recap/CHANGELOG.md` section (`scripts/release.py check`). `metadata.version` in `.claude-plugin/marketplace.json` equals the plugin version (`bump_plugin.py` keeps it so). Release tags `vX.Y.Z` are signed and created by the maintainer with `scripts/release.py tag --push --release`, never by Claude or CI.
- Commits: conventional, `git commit -s`, no AI attribution; work on `feat/*` branches, never commit to `main`.

## Development standard

Non-trivial changes follow the sdlc standard: run `/sdlc:change`. Artifacts go to
`docs/changes/YYYY-MM-DD-<slug>/` and are committed with the code.
