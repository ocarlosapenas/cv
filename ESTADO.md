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

- Task: ai-buddy issue 13, the markets sentence in the `backend` and `ai` summaries.
- Commit: 69817ef.
- Evidence: `make check VERSION=preview` passed with 170 tests, all variants on 2 pages. The
  deny-list and private value checks were skipped (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
