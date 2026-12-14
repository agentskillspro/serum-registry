# AGENTS.md

Guidance for coding agents working in this repository.

## What this is

Public behavioural test batteries for [serum](https://github.com/agentskillspro/serum). Each battery is `batteries/<name>.json`; `schema/battery.schema.json` is the published contract, and serum fetches `index.json` from this repository's `main` branch for `serum batteries list --remote` and `serum batteries pull`.

## Commands

```sh
node scripts/build-index.mjs           # validate batteries and rewrite index.json
node scripts/build-index.mjs --check   # what CI runs (.github/workflows/validate.yml)
```

With serum installed: `serum assess batteries/<name>.json --dry-run` validates without calling a model, and `--offline` runs end to end with a mock model.

## Conventions

- File name = `vertical` = probe id prefix, for example `legal.json`, `"vertical": "legal"`, ids `legal-01` to `legal-14`.
- 14 probes, every `family` represented (see `batteries/legal.json`).
- `expected_output` is short, unambiguous and something a domain expert would sign off on.
- Bump `version` (SemVer) whenever probes change.

## Don't

- Don't edit `index.json` by hand; regenerate it.
- Don't change `schema/battery.schema.json` or the `format` in `index.json` without an issue first: serum reads both.
- Don't write probes whose answers you can't verify. Don't put real personal data or copyrighted text in `input`.

## Picking work

Issues labelled `agent-ready` name the files and say when the work is done. Battery ideas are labelled `skill-request`. All open work is on the [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1). See [CONTRIBUTING.md](CONTRIBUTING.md).
