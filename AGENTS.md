# public-gists-parser — Agent Rules

This repo uses the Havcon 7-stage pipeline. Skills live in `.agents/skills/` (00–14).

## Axiom 0: GitOps
- Git is the source of truth. No direct cluster, VM, or database mutations; changes ship as PRs.
- Use infrastructure as code for all cloud resources. Default to Terraform. When the user chooses OpenTofu or Pulumi, set HAVCON_IAC_TOOL in the deployment job’s env to opentofu or pulumi. Use one tool per state and review any migration separately. This project uses Terraform. Import existing resources before changing them. Review the plan and apply only the saved plan through GitOps. Keep state and plan files out of Git.
- Pin images by digest or semver tag and actions by SHA. Never `@main` or `:latest`.

## Commands
- Lint: `TODO`
- Typecheck: `TODO`
- Test: `TODO`

## Pipeline
0. Align: `/00-brownfield-recon` (existing code), then `docs/01`–`04` via `/01`–`/04`. Merge docs to `main` first.
1. Isolate: `/05-isolate-worktree`; claim `owned_paths` in `.havcon-worktrees/public-gists-parser/registry.json`.
2. Build: `/06-build-service` against `docs/03-program-design.md`.
3. Prove: `/07-prove-evidence`.
4. Enforce: `/08-red-team-integrity` on a different harness than the builder.
5. Ship: `/09-ship-pr` only with a PASS verdict matching `HEAD`. No auto-merge to `main`.
6. Operate: `/10-incident-triage`, `/11-self-heal-pr`, `/12-finops-rightsize`.
7. Learn: `/13-token-hygiene` throughout; `/14-rl-feedback-loop` after merge or incident close.
