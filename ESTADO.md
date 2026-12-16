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

- Task: ai-buddy issue 66, the PDF summary as a list of 3 bullets for the `backend`, `ai` and `fde` variants. A summary value can be a list of 1 to 5 texts (`schemas/cv.schema.json`); `resolve` adds `basics.summaryItems` and joins the items into `basics.summary`; the template draws the bullets; `check_pdf.py` checks each item. The LinkedIn About stays in paragraphs.
- Commit: 2e7e990.
- Evidence: `make check VERSION=preview` and `make linkedin` passed (208 tests, every PDF in 2 pages, 3 summary items per variant, one `GTA San Andreas` in the LinkedIn text). The private value check was skipped (no `private/` in the agent clone).

## Next step

The owner reviews and merges the pull request. The LinkedIn profile edit by hand is still pending, and it now uses the new texts.

## Open points

In a git worktree, the pre-commit secret scan reads nothing and still passes.
