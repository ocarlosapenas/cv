# State

Updated on 2026-12-16.

## Goal

Keep the CV, its three variants and the LinkedIn material correct, verified and
reproducible from `cv.yaml`.

## Done criteria for the current version

`make check VERSION=preview` passes and the pull request checks are green.

## Task in progress

None.

## Last delivery

- Task: ai-buddy issue 72, `tools/check-commit-range` accepts the merge commit that GitHub writes for a pull request: a commit with two or more parents passes when its first line matches `^Merge pull request #[0-9]+ from [A-Za-z0-9._/-]+$`. Every other commit and every other merge subject still goes to `tools/check-commit-msg`, which did not change. The merge of this pull request changes `tools/**`, so the `release` workflow runs and drafts the release with the changes of issues 65 and 66.
- Commit: 0f45ee9.
- Evidence: `make check VERSION=preview` passed (216 tests, every PDF in 2 pages). The private value check was skipped (no `private/` in the agent clone).

## Next step

The owner reviews and merges the pull request. After the merge, check that the `release` workflow creates the draft release. The LinkedIn profile edit by hand is still pending, and it now uses the new texts.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
