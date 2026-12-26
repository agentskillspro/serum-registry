# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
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

[Unreleased]: https://github.com/agentskillspro/serum-registry/commits/main
