# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Reproducible full multilingual data-extraction study with four candidate models, four languages, 224 generations, 256 live judge evaluations, archived evidence and independent exact-output analysis (#7).
- Three matched data-extraction batteries (14 probes each): French (`data-extraction-fr`), Modern Standard Arabic (`data-extraction-ar`), and Moroccan Darija (`data-extraction-ary`).
- Tests for scripts/build-index.mjs, run in CI (#14).
- Six domain test batteries for serum, 14 probes each: `legal`, `finance`,
  `medical`, `code-review`, `customer-support` and `data-extraction`.
- A three-probe `demo` battery (v0.2.0) with general questions any model can
  answer.
- A JSON Schema for batteries (`schema/battery.schema.json`) for editor
  autocompletion, and `index.json` listing every battery for
  `serum batteries list --remote` and `serum batteries pull <name>`.
- CI that validates every battery and checks `index.json` is up to date.
- A guide to adding a test battery, issue forms and a pull request template.

### Changed
- CI checks that a battery's version is SemVer (#15).

### Fixed
- build-index.mjs --check reports a missing index.json instead of crashing (#17).

[Unreleased]: https://github.com/agentskillspro/serum-registry/commits/main
