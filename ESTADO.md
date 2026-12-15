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

- Task: ai-buddy issue 23, the "Earlier experience" block renders only for two or more earlier entries; one entry is a compact line.
- Commit: 98dcb45.
- Evidence: `make check VERSION=preview` passed with 193 tests. The private value check was skipped (no `private/` in the agent clone).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
