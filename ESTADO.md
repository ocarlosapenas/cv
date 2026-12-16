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

- Task: ai-buddy issue 65, the approved texts in `cv.yaml`: traffic 25M+, the new LinkedIn About paragraph, 6 AdMetricsPro highlights per variant, and the new texts of Revenda Mais, Softeo, PMPR and the homelab.
- Commit: 05e1479.
- Evidence: `make check VERSION=preview` and `make linkedin` passed (193 tests, every PDF in 2 pages). The private value check was skipped (no `private/` in the agent clone).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending, and it now uses the new texts.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
