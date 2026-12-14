# State

Updated on 2026-12-14.

## Goal

Keep the CV, its three variants and the LinkedIn material correct, verified and
reproducible from `cv.yaml`.

## Done criteria for the current version

`make check VERSION=preview` passes and the pull request checks are green.

## Task in progress

None.

## Last delivery

- Task: ai-buddy issue 11, one "Earlier experience" block in the PDF for old work entries.
- Commit: 994b0e9.
- Evidence: `make check VERSION=preview` passed with 170 tests. The deny-list and private
  value checks were skipped (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request, then edits the LinkedIn profile by hand.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
