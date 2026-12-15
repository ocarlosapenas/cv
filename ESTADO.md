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

- Task: ai-buddy issue 17, the `cv-review` skill (`.claude/skills/cv-review/SKILL.md`) and a README sentence.
- Commit: a1a7bcd.
- Evidence: `make lint` and `make check VERSION=preview` passed. The deny-list and private
  value checks were skipped (no `private/` in the agent clone).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
