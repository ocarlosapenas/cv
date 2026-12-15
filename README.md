# cv

CV as code: one `cv.yaml`, three role variants, each rendered to a tagged, ATS-clean
PDF and to a JSON Resume file, with automated checks on every output.

> **Phase 2:** `cv.yaml` holds real content under review. Claims marked
> `status: verify` are not confirmed yet.

## Quickstart

Requires Docker and make. Nothing else is installed on the host: every tool runs in a
pinned, network-less container (see `tools/`). The same image carries the lint and scan
tools (gitleaks, actionlint, zizmor, codespell, lychee), pinned in `tools/tools.env`.

```sh
tools/build.sh   # build the pinned toolchain image once
make check       # unit tests, render all variants, run every check
```

## Outputs

For each variant `backend`, `ai`, `fde`, under `build/<variant>/`:

| File | What |
|---|---|
| `cv.pdf` | US Letter, tagged PDF/UA-1, one column |
| `resume.json` | JSON Resume, validated against schema 1.3.1 |
| `resolved.json` | Render model the other outputs are built from |

## Editing

- Edit `cv.yaml` (schema: `schemas/cv.schema.json`; conventions at the top of the file).
- `make check` before every commit.
- `make hooks` once per clone enables the git hooks in `.githooks/`:
  - `commit-msg`: one-line subjects matching `^(feat|fix|chore): [A-Za-z0-9 ]+$`
    (no scope, no body, no trailers);
  - `pre-commit`: gitleaks on the staged diff, the deny-list and codespell on staged
    text files, actionlint and zizmor when a workflow changes, and `make check` when
    the CV, template, scripts, schemas or toolchain change.
- `make lint` runs the same tools over the whole tree and history, as CI does.
- `make keywords` ranks terms across many job descriptions (one `*.txt` per job in `JOBS`, default `private/jobs`) and shows the evidence for each, in `build/keywords.md`.
- `make bullets` writes `build/bullets.md`, a report of weak bullets in `cv.yaml` (no number, a management lead verb, over 40 words, or no company line); it never changes `cv.yaml` or fails the build.
- `make private` builds PDFs with private contact details into `build/private/`.
  They are never published.

## Keeping the CV current

The `cv-propose` skill (`.claude/skills/cv-propose/SKILL.md`) reads new evidence (a dated
evolution log, session notes and merged pull requests) and writes English bullet
proposals to `private/proposals/<date>.md` for review. Configure the sources in
`private/cv-propose.yaml` (format: `cv-propose.example.yaml`). Only approved bullets reach
`cv.yaml`; unconfirmed numbers enter with `status: verify`, which blocks releases until
they are confirmed. A quarterly issue (`reminder.yml`) is the prompt to run it.

The `cv-review` skill (`.claude/skills/cv-review/SKILL.md`) gives a variant to two fresh readers with no context and checks its text against `cv.yaml`; the report goes to `private/reviews/`.

## CI and releases

Every workflow builds the same pinned image from `tools/Dockerfile` and runs the same
`make` targets as the local machine.

| Workflow | When | What |
|---|---|---|
| `pr.yml` | every pull request | commit rule on every commit; `make check`, LinkedIn limits; a sticky comment with page images, a visual diff and a text diff against the base branch |
| `security.yml` | PRs, pushes to `main`, weekly | commit rule on every push to `main`; `make lint` (gitleaks over the whole history, codespell, actionlint, zizmor) and `make scan-history` |
| `links.yml` | weekly, PRs that change `cv.yaml` | `make links`: lychee over `cv.yaml` and the links inside each PDF |
| `release.yml` | pushes to `main` that change the CV | builds, checks and gates, then creates a **draft** release; publishing stays manual |
| `reminder.yml` | quarterly | opens a "Quarterly CV review" issue |

Releases use CalVer `YYYY.MM.DD-NN`, printed in every PDF footer and checked on every
page. A release is blocked while any claim in `cv.yaml` has `status: verify`
(`make release-gate`). A pull request labelled `skip-release` does not create a draft.
Each release carries a constant name per variant plus a dated copy, so these links
always point to the newest published release:

- `https://github.com/ocarlosapenas/cv/releases/latest/download/Carlos-Apenas-Resume-Backend.pdf`
- `https://github.com/ocarlosapenas/cv/releases/latest/download/Carlos-Apenas-Resume-AI.pdf`
- `https://github.com/ocarlosapenas/cv/releases/latest/download/Carlos-Apenas-Resume-FDE.pdf`

## Coding agents

- [AGENTS.md](AGENTS.md) holds the rules for coding agents, including the validation command.
- [ESTADO.md](ESTADO.md) holds the current state of the project.
- Agents open pull requests; only the owner merges.

## Privacy

See [CONFIDENTIALITY.md](CONFIDENTIALITY.md). In short: no phone or address in this
repository, a local deny-list for confidential terms, and checks that fail on any
private value or hidden text in a public output.

## Design

See [docs/design.md](docs/design.md).
