# cv

Instructions for coding agents. Keep this file under 60 lines.

## What this is

CV as code: one `cv.yaml`, three role variants, each rendered to a tagged PDF and a
JSON Resume file, with automated checks on every output. See `README.md`.

## How to run

Requires Docker and make. Every tool runs in a pinned container (see `tools/`).

```sh
tools/build.sh   # build the pinned toolchain image once
make hooks       # enable the git hooks, once per clone
```

## Validation command

```sh
make check VERSION=preview
```

CI runs the same command. Work is done only when it passes. `make lint` runs the
secret, spelling and workflow checks that CI also requires.

## Commit rule

One-line subject matching `^(feat|fix|chore): [A-Za-z0-9 ]+$`. No scope, no body, no
trailers. `tools/check-commit-range` enforces it in CI.

## Never

- Merge a pull request, push to `main`, or force push.
- Edit `.github/workflows/` to make a check pass.
- Delete, skip or disable a test or a check.
- Change CV claims (`cv.yaml` content) unless the task says so. Claims need the
  owner's confirmation.
- Read or commit anything under `private/` (see `CONFIDENTIALITY.md`).
- Work outside the scope of the task.

## State

`ESTADO.md` holds the current state of the project. Read it before you start and
update it before you finish.
