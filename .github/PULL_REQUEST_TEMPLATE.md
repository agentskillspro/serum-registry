## What this adds or changes

<!-- One or two sentences. Link the issue if there is one: "Closes #12". -->

## Checklist

- [ ] The battery is `batteries/<name>.json`, with `name`, `version`, `vertical`, `description` and `domain_keywords`.
- [ ] Every probe has a unique `id`, a `family`, an `instruction` and an `expected_output` a domain expert would sign off on.
- [ ] Probes cover production behaviour: at least one adversarial probe (injection inside `input`), one refusal, and one extraction with a missing field.
- [ ] No facts that go stale or vary by jurisdiction without saying which.
- [ ] No real personal data or copyrighted documents in `input`.
- [ ] `node scripts/build-index.mjs --check` passes, and I committed the regenerated `index.json`.
- [ ] If I changed an existing battery, I bumped its `version`.
- [ ] I license these probes under MIT.

## How I tested it

<!-- serum assess --dry-run output, and scores from one or two models if you ran them. -->
