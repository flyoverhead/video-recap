# Spec: rename video-summary to video-recap

Intent: `intent.md` in this folder.

## Approach

The change is mechanical: every `video-summary`, `video_summary` and `VIDEO_SUMMARY` reference
becomes `video-recap` or `VIDEO_RECAP`. `git mv video-summary video-recap` keeps file history.
Four places need real design:

1. **Release tags `vX.Y.Z`.** The marketplace gets `metadata.version`, which turns on
   `release.py`'s marketplace mode. Its version always equals the plugin version.
   `release.py` gains one rule for a marketplace with exactly one plugin:
   - the marketplace CHANGELOG is that plugin's CHANGELOG when no root `CHANGELOG.md` exists;
   - the check that new entries name changed plugins is skipped, because the only plugin needs
     no naming.

   `bump_plugin.py` also writes `metadata.version` when the marketplace has one plugin. One
   `bump_plugin.py video-recap 0.4.0` then satisfies every check. Both scripts are copied to
   devops-plugins in a follow-up pull request; devops-plugins has 23 plugins, so its
   behaviour does not change.
2. **Cache folder** *(changed at review on 2026-12-13, at the maintainer's request)*. Only
   `~/.cache/video-recap` and `~/.config/video-recap` are used. The old folders are neither
   read nor moved. The maintainer deleted `~/.cache/video-summary`; its finished video lives in
   `~/Movies`, and the cache held only intermediates. The first design moved the old folders
   on first use; the review showed that a failed or repeated move could leave two caches and a
   notice inviting deletion of the un-moved one.
3. **Environment variables.** `VIDEO_RECAP_CACHE_DIR`, `VIDEO_RECAP_WHISPER_BIN` and
   `VIDEO_RECAP_WHISPER_MODEL`. `VIDEO_SUMMARY_CACHE_DIR` is ignored, so only the new cache
   folder is ever used. The old whisper names are read when the new one is
   unset.
4. **Existing tags.** They are renamed by the maintainer with the commands below, not by a
   script feature.

Rejected:
- **A per-repository tag-prefix setting in `release.py`:** it would add a third mode for one
  repository. The single-plugin rule reuses marketplace mode.
- **Moving the plugin CHANGELOG to the root:** a plugin should carry its CHANGELOG.
- **Reading the old cache in place forever, or moving it on first use:** two paths and
  migration edge cases for a cache that holds only intermediates.
- **Keeping `video-summary--v*` tags beside `v*`:** it would leave two names for one release.

## Interfaces

*(public interface)* changes:

| Old | New |
|---|---|
| plugin and marketplace `video-summary` | `video-recap` |
| `/video-summary:<skill>`, agents `video-summary:<agent>` | `/video-recap:<skill>`, `video-recap:<agent>` |
| directory `video-summary/` | `video-recap/` |
| `VIDEO_SUMMARY_CACHE_DIR` | `VIDEO_RECAP_CACHE_DIR`; the old name is ignored |
| `VIDEO_SUMMARY_WHISPER_BIN`, `_WHISPER_MODEL` | `VIDEO_RECAP_*`; the old names are read when the new one is unset |
| `~/.cache/video-summary` | `~/.cache/video-recap`; the old folder is not read |
| `~/.config/video-summary/preferences.md` | `~/.config/video-recap/preferences.md`; the old file is not read |
| tags `video-summary--vX.Y.Z` | `vX.Y.Z` |
| repository `flyoverhead/video-summary` | `flyoverhead/video-recap` |
| `pyproject.toml` `name` | `video-recap` |

**Versions.** The plugin goes from 0.2.1 to 0.3.0, because the command names change.
`metadata.version` is also 0.3.0.

**`marketplace.json`:**
- `renames: {"video-summary": "video-recap"}`, so an install of the old ID is pointed at the new
  plugin.
- The marketplace `name` becomes `video-recap`. A marketplace rename is not covered by
  `renames`, so the maintainer re-adds the marketplace (commands below).

**`release.py`**, single-plugin marketplace rule:
- `market_log(repo, ref)` returns the root `CHANGELOG.md` when it exists. Otherwise, with one
  plugin, it returns that plugin's CHANGELOG.
- The name check runs only when the marketplace has more than one plugin.

**`bump_plugin.py <plugin> <version>`** also sets `metadata.version` when the marketplace has
exactly one plugin.

**Maintainer commands**, run in this order after the merge:

```bash
# 1. Remove the old install while its marketplace path still exists, then rename the repository
#    (GitHub redirects the old URL) and the local clone
claude plugin uninstall video-summary@video-summary
claude plugin marketplace remove video-summary
gh repo rename video-recap --repo flyoverhead/video-summary
mv ~/git/github/ai/video-summary ~/git/github/ai/video-recap
cd ~/git/github/ai/video-recap && git remote set-url origin git@github.com:flyoverhead/video-recap.git
git switch main && git pull --ff-only

# 2. Re-create the old tags as vX.Y.Z (same commit, same message), move the releases, then delete the old tags
for v in 0.1.0 0.2.0 0.2.1; do
  old=video-summary--v$v
  git for-each-ref "refs/tags/$old" --format='%(contents)' | sed '/^-----BEGIN PGP SIGNATURE-----/,$d' > "/tmp/tag-$v.txt"
  git tag -s --cleanup=verbatim -F "/tmp/tag-$v.txt" "v$v" "$old^{commit}"
done
git push origin v0.1.0 v0.2.0 v0.2.1
for v in 0.1.0 0.2.0 0.2.1; do gh release edit "video-summary--v$v" --tag "v$v"; done
git push origin --delete video-summary--v0.1.0 video-summary--v0.2.0 video-summary--v0.2.1
git tag -d video-summary--v0.1.0 video-summary--v0.2.0 video-summary--v0.2.1

# 3. Tag the rename release
python3 scripts/release.py tag --dry-run
python3 scripts/release.py tag --push --release        # v0.3.0

# 4. Install from the new marketplace
claude plugin marketplace add ~/git/github/ai/video-recap
claude plugin install video-recap@video-recap
```

Step 2 must come before step 3: `release.py` takes `v0.3.0`'s notes from the previous `v*`
tag, so the renamed `v0.2.1` has to exist first. The plan checks the exact `gh release edit
--tag` and `claude plugin` syntax.

## Behaviour

- **Cache:** a project analysed before 0.3.0 is analysed again into `~/.cache/video-recap`.
  The plugin never touches `~/.cache/video-summary`.
- **Old whisper environment variables:** honoured silently.
- **`release.py check` on this pull request:** the plugin `video-recap` is new, so it needs no
  bump. The marketplace version appears for the first time (bootstrap), so it needs only a new
  CHANGELOG section, found in `video-recap/CHANGELOG.md` through the single-plugin rule.
- **Old installs:** skills already loaded in a running session keep the old name until
  restart. Saved project files (`brief.json`, `moments.json`, `clips.json`) don't contain the
  plugin name, so they keep working.
- **Footage and project outputs:** never touched.

## Rollback

- Code: revert the merge.
- Repository: `gh repo rename video-summary`.
- Cache: none needed; the old cache was deleted and is rebuilt by analysis.
- Tags: the old messages are preserved in the new tags, so `video-summary--v*` can be re-created
  the same way, with new signatures.
- Install: reverse step 4.

## Testing

- **Rename:** every existing test passes after renaming. A guard test fails if any tracked file
  outside `docs/changes/` and `CHANGELOG.md` still contains `video-summary` or `VIDEO_SUMMARY`,
  except the compatibility code and its tests.
- **New tests:**
  - the old cache folder and `VIDEO_SUMMARY_CACHE_DIR` are neither read nor moved;
  - the old whisper variable is honoured, and the new one wins;
  - tests never see the real home folder;
  - `release.py`: the single-plugin rule (CHANGELOG fallback, no name check, `tag` plans
    `v<version>`). These tests go in the shared `test_release.py`;
  - `bump_plugin.py` syncs `metadata.version` for one plugin and not for two.
- **Gates:** `python3 -m pytest -v`, the global pre-commit hook,
  `release.py check --base origin/main`, `release.py tag --dry-run` (prints `--- v0.3.0`), and
  `claude plugin validate .`.
- **Not run:** `scripts/eval.sh` (it costs model runs). Name-only changes are covered by the
  guard test.

## Out of scope

- Behaviour changes to any skill.
- Rewriting history in past change folders and CHANGELOG entries, which keep the old name.
- The devops-plugins sync pull request: a follow-up after this merges.
- The profile row: a follow-up after the repository rename.
