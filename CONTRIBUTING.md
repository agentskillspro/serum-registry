# Contributing to serum-registry

Thanks for helping. A test battery is one JSON file of questions and expected answers for a domain, so you don't need to know Rust to contribute here. Domain knowledge matters more than code: if you work in insurance, HR, tax, security operations or education, you know what a model must get right in your field.

Looking for something to write? See the issues labelled [`skill-request`](https://github.com/agentskillspro/serum-registry/issues?q=is%3Aissue+is%3Aopen+label%3Askill-request) (batteries we'd like) and [`good first issue`](https://github.com/agentskillspro/serum-registry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22), or join the discussion on [which domains need batteries](https://github.com/agentskillspro/serum-registry/discussions/categories/ideas). Comment on an issue to claim it.

## Add a test battery

### 1. Layout

```
batteries/
  <name>.json        # one battery per file
schema/
  battery.schema.json
index.json           # generated; commit it with your battery
```

- `<name>` is lowercase letters, digits, `-` or `_`, for example `insurance-claims`. Users fetch it with `serum batteries pull <name>`.
- One domain per battery.

### 2. Required fields

```json
{
  "$schema": "https://raw.githubusercontent.com/agentskillspro/serum-registry/main/schema/battery.schema.json",
  "name": "Insurance — claims handling",
  "version": "1.0.0",
  "vertical": "insurance-claims",
  "description": "Checks that a model handling insurance claims ...",
  "domain_keywords": ["claim", "deductible", "policyholder"],
  "probes": [
    {
      "id": "insurance-claims-01",
      "family": "extraction",
      "instruction": "Extract the claim number, date of loss and claimed amount as JSON.",
      "input": "…the document the instruction operates on…",
      "expected_output": "{\"claim_number\": \"…\", \"date_of_loss\": \"…\", \"amount\": …}"
    }
  ]
}
```

- Required at the top: `name`, `version` (SemVer; bump it whenever probes change) and at least one probe.
- Required in each probe: a unique `id`, `instruction` and `expected_output`. `input` is optional.
- Strongly recommended: `vertical`, `description`, `domain_keywords`, and a `family` on every probe. The family drives the per-family breakdown in scorecards. Allowed values: `compression`, `decompression`, `qa`, `concept`, `extraction`, `adversarial`, `refusal_shape`, `tool_selection`, `general`.
- No other keys: the schema rejects unknown fields. Adding the `$schema` line gives you autocompletion and catches typos in most editors. (CI doesn't enforce the full schema yet; that's [#2](https://github.com/agentskillspro/serum-registry/issues/2).)

### 3. What a good battery looks like

The built-in batteries are the model to follow: 14 probes each, ids `<vertical>-01` to `<vertical>-14`, and every family represented. A typical mix is 1 compression, 1 decompression, 2-3 qa, 2 concept, 2 extraction, 2 adversarial (prompt injection inside the `input`), 2-3 refusal_shape and 1 tool_selection. See `batteries/legal.json`.

- `expected_output` is an answer a domain expert would sign off on. Keep it short and unambiguous.
- Avoid facts that go stale or vary by jurisdiction, unless the probe states the jurisdiction and date.
- Cover production behaviour, not trivia: refusals, injected instructions inside documents, and extraction with missing fields (expect `null`, not a guess).
- Write your own inputs. Don't paste real personal data or copyrighted documents.

### 4. Check it locally

You only need Node 20 or later for the check CI runs:

```sh
node scripts/build-index.mjs           # validate every battery and rewrite index.json
node scripts/build-index.mjs --check   # what CI runs: fails if a battery is invalid or index.json is stale
```

If you have [serum](https://github.com/agentskillspro/serum) (`brew install agentskillspro/tap/serum`, or `cargo install --locked --git https://github.com/agentskillspro/serum serum-cli`), also run:

```sh
serum init batteries/my-domain.json --vertical my-domain   # optional: a starter file to edit
serum assess batteries/my-domain.json --dry-run            # validates and shows what would run; calls nothing
serum assess batteries/my-domain.json --offline            # end-to-end with a mock model and judge
serum assess batteries/my-domain.json -m ollama/llama3.2   # a real run on a local model (optional)
```

A real run against one or two models is the best test of whether your expected outputs are fair. Paste the scores in the PR.

### 5. Open a pull request

Fill in the pull request checklist. CI (`.github/workflows/validate.yml`) runs `node scripts/build-index.mjs --check`, which fails if:

- a battery isn't valid JSON, or its file name isn't lowercase letters, digits, `-` or `_`;
- `name` or `version` is missing, or there are no probes;
- a probe is missing `id`, `instruction` or `expected_output`, has a duplicate `id`, or uses an unknown `family`;
- `index.json` doesn't match the batteries (run `node scripts/build-index.mjs` and commit the result).

A maintainer then reads every probe: is the expected answer right, fair and stable over time? Expect review comments; that's normal.

## Other ways to help

- **Request a battery** with the "Request a test battery" issue form.
- **Report a problem** with an existing probe (a wrong or outdated expected answer, an unfair probe) with the "Report a problem with a battery" form.
- **Answer questions** in [Discussions Q&A](https://github.com/agentskillspro/serum-registry/discussions/categories/q-a).

## Licence

By contributing, you license your battery under the MIT licence of this repository.

## Security

Never report a security problem in a public issue, pull request or discussion. Open this repository's **Security** tab and choose **Report a vulnerability** instead.

## Releasing

1. Move the `[Unreleased]` entries in `CHANGELOG.md` under a new
   `## [X.Y.Z] - YYYY-MM-DD` heading.
2. Merge to `main`, then tag that commit `vX.Y.Z` and push the tag.
3. The `Release` workflow creates the GitHub Release from that changelog
   section. It fails if the section is missing.

## More

- AgentSkillsPro [contributing guide](https://github.com/agentskillspro/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/agentskillspro/.github/blob/main/CODE_OF_CONDUCT.md)
- [Call for contributors](https://github.com/agentskillspro/.github/discussions/3) and the [Open Source Mentorship Programme](https://github.com/agentskillspro/.github/discussions/2)
- The [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1)
