# Plan: rename video-summary to video-recap

Tier: feature. Spec: `spec.md` in this folder.

## Tasks

1. **Release scripts: single-plugin rule, tests first.**
   - Files: `tests/test_release.py`, `scripts/release.py`, `tests/test_bump_plugin.py`,
     `scripts/bump_plugin.py`.
   - Tests:
     - `release.py` with a one-plugin marketplace and `metadata.version`: `check` uses the
       plugin CHANGELOG when there is no root `CHANGELOG.md`, and needs no name in the entry;
     - `release.py` with a two-plugin marketplace still requires the name;
     - `tag` plans `v<version>`, with notes from the plugin CHANGELOG;
     - `bump_plugin.py` sets `metadata.version` with one plugin, and leaves it alone with two or
       when it's absent.
   - Done when: the new tests pass and the existing ones still pass.
2. **Compatibility code, tests first.**
   - Files: `video-summary/scripts/common.py`, `speech.py`, `prefs.py`; tests in
     `tests/test_common.py`, `tests/test_speech.py`, `tests/test_prefs.py`.
   - Tests:
     - the cache is renamed once from the old folder; when both exist, the new one is used and
       the notice names the old one; when the rename fails, the error names both paths;
     - preferences move the same way;
     - `VIDEO_SUMMARY_*` is honoured when `VIDEO_RECAP_*` is unset, and the new name wins when
       both are set.
   - Done when: the tests pass.
3. **Rename sweep.**
   - Files:
     - `git mv video-summary video-recap`;
     - every file from `git grep -il video-summary` outside `docs/changes/2026-12-12-*`, so
       skills, agents, evals, tests, `scripts/eval.sh`, README, CLAUDE.md, `pyproject.toml`,
       `plugin.json` and `marketplace.json`.
   - Do not touch existing CHANGELOG sections.
   - Test: a new `tests/test_naming.py` guard. It fails on any tracked file containing
     `video-summary`, `video_summary` or `VIDEO_SUMMARY`, except:
     - `docs/changes/2026-12-12-*/`, this folder and `CHANGELOG.md`;
     - the compatibility constants and their tests;
     - `marketplace.json` `renames`;
     - the README migration section.
   - Done when: the guard passes and so does the full pytest run.
4. **Versions and CHANGELOG.**
   - Run `python3 scripts/bump_plugin.py video-recap 0.3.0`. It updates `plugin.json`, the
     marketplace entry, `metadata.version` (added first) and `pyproject.toml`.
   - Add `marketplace.json` `renames: {"video-summary": "video-recap"}`, and rename the
     marketplace to `video-recap`.
   - Add a `## 2026-12-13` section to `video-recap/CHANGELOG.md`: Changed, the rename with
     every new name and its `**Action:**` steps; Changed, release tags become `vX.Y.Z`.
   - Test: `release.py check --base origin/main` in a scratch clone, `release.py tag --dry-run`,
     and `claude plugin validate .`.
   - Done when: `check` exits 0, the dry-run plans `v0.3.0` (before the tag rename, its notes
     start at the first section), and validate passes.
5. **Docs.**
   - The README gets the new name, a "Migrating from video-summary" section with the maintainer
     commands from the spec, and a "Releasing" section for `vX.Y.Z`. The CLAUDE.md rule line
     changes to match.
   - Test: read through, and the guard.
   - Done when: the docs match the spec.
6. **Gates and review.** Run Verification below, compare the diff with this plan, then run the
   code review.

Follow-ups, each after this change merges and on the user's yes:

7. **devops-plugins:** a sync pull request for `release.py`, `bump_plugin.py` and their tests,
   with no behaviour change for 23 plugins.
8. **Profile:** after the repository rename, change the video-summary row to the video-recap
   name, link and badges.

## Verification

```bash
python3 -m pytest -q
python3 scripts/release.py check --base origin/main     # scratch clone with the change committed
python3 scripts/release.py tag --dry-run
claude plugin validate .
~/.pre-commit/hooks/pre-commit                           # global PT hook, staged files
```

## Deviations
- 2026-12-13 Task 2: the migration runs when `common` is imported, so the first run of any
  script moves the cache. During the first full test run, `common` was imported with the real
  `HOME`, and that moved the maintainer's `~/.cache/video-summary` (6.3 GB, `altai`) to
  `~/.cache/video-recap`. It was moved back right away; it was an in-place rename and nothing
  was lost. `tests/conftest.py` now points `HOME` and `VIDEO_RECAP_CACHE_DIR` at a temporary
  directory before importing `common`. `test_tests_never_see_the_real_home` asserts it, and
  `test_cache_root_default_without_env` runs with a temporary `HOME`.
- 2026-12-13 Task 3: the guard allows `tests/conftest.py` too, because it clears
  `VIDEO_SUMMARY_CACHE_DIR`. `prefs.py` imports `migrate` and `OLD_NAME` from `common`.
- 2026-12-13 Task 4: `metadata.description` was added beside `metadata.version`.
  `claude plugin validate` warns when a marketplace has no description.
- 2026-12-13 Review (maintainer decision): folder migration was removed. The plugin uses only
  `~/.cache/video-recap` (or `VIDEO_RECAP_CACHE_DIR`) and `~/.config/video-recap`; it neither
  reads nor moves the old folders, and ignores `VIDEO_SUMMARY_CACHE_DIR`. `common.migrate()` and
  its tests are gone, replaced by tests that the old folder and variable are ignored. The
  maintainer had `~/.cache/video-summary` deleted after its contents were checked: render
  intermediates plus a manifest whose output is now `~/Movies/camera/altai/08.2026.mp4`. This
  makes the review findings about migration races, repeated notices and failed moves moot.
- 2026-12-13 Review: `tests/conftest.py` removes its temporary `HOME` at exit. The guard exempts
  only the `env()` fallback lines in `common.py`. `bump_plugin.py` counts only `./`-sourced
  plugins, like `release.py`. The spec's maintainer commands remove the old install before the
  clone is moved. README notes that `--at` works only on commits from 0.3.0 on. CHANGELOG entries
  all carry `**Action:**`.
- 2026-12-13 Task 5: the README "Migrating" section carries the user-facing steps. The one-time
  maintainer commands (repository rename, tag re-creation, release move) stay in `spec.md` and
  the pull request, not the README.
