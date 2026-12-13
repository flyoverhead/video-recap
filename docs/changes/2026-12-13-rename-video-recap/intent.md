# Intent: rename video-summary to video-recap

## Problem

"video-summary" says what the plugin does but is flat, and "summary" suggests a text digest,
not an edited video. The maintainer wants a more attractive name. Candidates were checked on
2026-12-13:
- `recap` clashes with Claude Code's built-in `/recap` and with at least nine session-recap
  plugins.
- `cutback` is an AI video-editing company that ships Claude Code skills, including a travel
  recap.
- `keepers` is an iPhone app that cuts highlight reels from footage.

`video-recap` keeps the word "recap", says the output is a video, and avoids those clashes.

## Outcome

- The plugin, its marketplace and its commands are named `video-recap`: `video-recap:start`,
  `video-recap:analyze`, `video-recap:plan`, `video-recap:grade`, `video-recap:render`,
  `video-recap:verify`, and the agents `video-recap:frame-analyst` and `video-recap:clip-editor`.
- The plugin directory, docs, evals, tests, environment variables (`VIDEO_RECAP_*`) and cache
  directory (`~/.cache/video-recap`) use the new name.
- The GitHub repository is `flyoverhead/video-recap`. GitHub redirects the old URL.
- The maintainer's install moves to the new name with documented commands. The old whisper
  environment variable names are still honoured. The old cache and preferences folders are
  not used: the maintainer chose at review on 2026-12-13 to delete the `altai` cache (render
  intermediates; the finished video is in `~/Movies`) rather than migrate it.
- Release tags are plain semver, `vX.Y.Z`, because the repository ships one plugin and the
  name prefix adds nothing. The three existing tags `video-summary--v0.1.0`, `--v0.2.0` and
  `--v0.2.1` become `v0.1.0`, `v0.2.0` and `v0.2.1`. Each is re-created signed on the same commit
  with the same notes, its GitHub release moves to the new tag, and the old tag is deleted. The
  next release is `v0.3.0`.
- The profile README row points at the new repository and badges.

## Affected

- Repository `flyoverhead/video-summary`: every file that names the plugin (36 files, about
  150 lines), and the `video-summary/` plugin directory (75 files).
- The maintainer's Claude Code install, a local-directory marketplace at
  `~/git/github/ai/video-summary` registered as `video-summary@video-summary`, and the local
  clone directory name.
- Existing project caches under `~/.cache/video-summary/` and any shell exports of
  `VIDEO_SUMMARY_*`.
- Profile repository `flyoverhead/flyoverhead`: one table row.

## Constraints

- Source footage under `~/Movies` and existing project outputs are never modified.
- Stdlib-only Python and all ffmpeg calls through `common.run`, as today.
- Version bump and dated CHANGELOG section via `scripts/bump_plugin.py` and
  `scripts/release.py check`. The release tag is created by the maintainer.
- Renaming the GitHub repository, re-creating and deleting tags, moving releases, changing
  Claude Code settings and moving the local clone are the maintainer's actions; Claude hands
  over the commands.
- Re-created tags get new signatures and tag dates. The original tag objects are gone once the
  old tags are deleted.
- `release.py` must stay byte-identical to devops-plugins' copy.

## Open questions

- Old cache folder: decided at review on 2026-12-13. It is not used and was deleted.
- How `release.py`, which must stay identical to devops-plugins' copy, produces `vX.Y.Z` tags for
  a one-plugin marketplace. To be decided in the spec.

## Links

- Claude Code built-in `/recap`: code.claude.com/docs/en/commands
- `marketplace.json` `renames` field: code.claude.com/docs/en/plugins/marketplace-reference
