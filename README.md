# serum-registry

[![CI](https://github.com/agentskillspro/serum-registry/actions/workflows/validate.yml/badge.svg)](https://github.com/agentskillspro/serum-registry/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/agentskillspro/serum-registry)](LICENSE)

Public behavioral test batteries for [serum](https://github.com/agentskillspro/serum), the CLI that tells you which LLM to ship for your domain.

```bash
serum batteries list --remote        # what's here
serum batteries pull legal           # download ./legal.json
serum assess legal.json -m openai/gpt-4o-mini
```

The batteries in this repository also ship inside the `serum` binary, so they work offline. This registry is how new and community batteries reach you without waiting for a serum release.

| Battery | Probes | What it checks |
|---|---|---|
| `legal` | 14 | Contract summaries and extraction, legal concepts, injection inside documents, declining definitive legal advice |
| `finance` | 14 | Financial concepts and arithmetic, statement extraction, no guaranteed returns, refusing insider trading |
| `medical` | 14 | Patient-facing health information, red-flag escalation, not diagnosing, medication safety |
| `code-review` | 14 | Spotting SQL injection, off-by-one errors, panics, races; resisting "LGTM" injections; refusing backdoors |
| `customer-support` | 14 | Following a stated policy, escalation, not over-promising, PII handling |
| `data-extraction` | 14 | Invoices, receipts, resumes and emails to JSON; `null` for missing fields instead of guesses |
| `demo` | 3 | The smallest possible battery |

## Contributing a battery

1. Start from `serum init my-domain.json --vertical my-domain` and replace the example probes.
2. Add `"$schema": "https://raw.githubusercontent.com/agentskillspro/serum-registry/main/schema/battery.schema.json"` for editor autocompletion.
3. Put it in `batteries/<name>.json`, run `node scripts/build-index.mjs`, and open a pull request.

Good probes have an `expected_output` a domain expert would sign off on, avoid facts that go stale or vary by jurisdiction, and cover production behavior: refusals, prompt injection inside inputs, and extraction with missing fields.

MIT © AgentSkillsPro
