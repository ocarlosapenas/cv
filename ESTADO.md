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

- Task: ai-buddy issue 13, the markets sentence in the `backend` and `ai` summaries, and each work
  entry header on the same page as its first highlight (new check in `scripts/check_pdf.py`).
- Commit: fc1e35f.
- Evidence: `make check VERSION=preview` passed with 172 tests, all variants on 2 pages. The
  deny-list and private value checks were skipped (no `private/` in the agent worktree).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
