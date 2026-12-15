# State

Updated on 2026-12-15.

## Goal

Keep the CV, its three variants and the LinkedIn material correct, verified and
reproducible from `cv.yaml`.

## Done criteria for the current version

`make check VERSION=preview` passes and the pull request checks are green.

## Task in progress

None.

## Last delivery

- Task: ai-buddy issue 14, `basics.keyline` technology line under the summary and the `backend` skills moved below the work history.
- Commit: d3d3a83.
- Evidence: `make check VERSION=preview` passed with 174 tests and all three PDFs at 2 of 2 pages. The deny-list and private value checks were skipped (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
