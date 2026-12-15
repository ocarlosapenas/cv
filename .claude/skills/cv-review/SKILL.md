---
name: cv-review
description: Use when the owner asks for a cold read of a CV variant, a recruiter first-impression review, or a check that the PDF text says nothing that cv.yaml does not say.
---

# cv-review

Review one CV variant as a reader with no context, then check it against its source.
Every finding is a **proposal** for the owner.

## Rules

- Never edit `cv.yaml`. Every finding is a proposal for the owner.
- The subagents receive nothing but the CV text: no repository, no notes, no job
  description, no other file.
- The report stays under `private/` and is never committed.

## 1. Variant and build

Ask which variant to review: `backend`, `ai` or `fde`. Run
`make check VERSION=preview`. If it fails, stop and report the failure. Use
`build/<variant>/cv.txt` as the CV text.

## 2. Cold read

Start a fresh subagent. Give it only the text of `build/<variant>/cv.txt`, cut to the
first third. Tell it to read as a recruiter with 20 seconds. It answers:

- the role and level it sees;
- the years of experience;
- the three main skills;
- the markets;
- whether it would read on, with the reason.

## 3. Full read

Start a second fresh subagent. Give it only the whole text of `build/<variant>/cv.txt`.
It lists:

- claims it does not understand;
- bullets with no result;
- repeated ideas;
- five questions an interviewer would ask.

## 4. Source check

Compare every number and every technology name in `build/<variant>/cv.txt` with
`cv.yaml`. List each one that `cv.yaml` does not contain, with the line of the CV text.

## 5. Report

Write the three results to `private/reviews/<date>-<variant>.md` (`<date>` is
`YYYY-MM-DD`). Create the folder if it is missing. Show the owner a short summary:
the cold read answers, the top three full-read findings, and the count of source-check
mismatches.

## Common mistakes

| Mistake | Fix |
|---|---|
| Giving a subagent the repository or the job description | The input is the CV text only |
| Fixing a finding in `cv.yaml` | List it as a proposal; the owner decides |
| Saving the report outside `private/` | Use `private/reviews/` only |
