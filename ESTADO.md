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

- Task: ai-buddy issue 12, short stack list by category in the LinkedIn About.
- Commit: d123b17.
- Evidence: `make check VERSION=preview` passed. `make linkedin` reported 0 fields over the limit,
  and the three PDF texts are unchanged. The deny-list and private value checks were skipped
  (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request, then edits the LinkedIn profile by hand.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
