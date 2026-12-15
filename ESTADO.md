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

- Task: ai-buddy issue 15, `make keywords` and `scripts/keyword_rank.py` to rank terms across many job descriptions.
- Commit: b967471.
- Evidence: `make check VERSION=preview` passed. The deny-list and private value checks were skipped (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
