# AI Collaboration Workflow

This repository uses GitHub as the shared workspace for ChatGPT and Claude.

## Roles

- **ChatGPT — project lead and reviewer:** breaks work into small tasks, defines acceptance criteria, reviews pull requests, checks edge cases, and helps prioritize the roadmap.
- **Claude — implementation engineer:** implements assigned issues on a dedicated branch, adds or updates tests and documentation, and opens a pull request.
- **Repository owner — maintainer:** approves changes and decides when pull requests are merged.

These are workflow roles, not an automatic connection between the AI services. Each assistant must be given the relevant GitHub issue or pull request link in its own interface.

## Rules of collaboration

1. Keep `main` stable. Do not commit feature work directly to `main`.
2. One issue should describe one focused change.
3. Before coding, read the issue, current README, and relevant source files.
4. Create a branch from the latest `main`, using a name such as `feat/issue-12-short-description` or `fix/issue-13-short-description`.
5. Keep changes scoped to the issue. Do not rewrite unrelated files.
6. Add or update tests for behavior changes. Run the test suite and report the exact command and result.
7. Open a pull request targeting `main`. Link the issue with `Closes #<number>`.
8. In the PR description, include: summary, files changed, tests run, known limitations, and any manual steps.
9. ChatGPT reviews the diff for correctness, maintainability, regressions, security, and whether the acceptance criteria are met.
10. Address review feedback in the same branch. Merge only after the maintainer approves.

## Task handoff template

When assigning work to Claude, provide:

- **Issue:** link and number
- **Goal:** the intended user-visible outcome
- **Scope:** files or modules likely involved
- **Acceptance criteria:** observable conditions that must pass
- **Constraints:** compatibility, dependencies, language, and performance requirements
- **Validation:** tests and commands to run

## Pull request checklist

- [ ] PR targets `main` and links the issue
- [ ] Change is limited to the task scope
- [ ] Tests added or updated where appropriate
- [ ] Tests run; exact result reported
- [ ] README or usage docs updated when needed
- [ ] No secrets, API keys, personal data, or generated temporary files committed
- [ ] Known limitations documented

## Important security notes

Never paste API keys, access tokens, passwords, or private user data into issues, commits, or pull requests. Store secrets only in the appropriate local environment or GitHub Actions secrets. Treat AI-generated code as untrusted until reviewed and tested.
