# Matched multilingual data-extraction pilot (issue #7)

**Status:** structurally validated; French, Modern Standard Arabic and Darija
translations reviewed and confirmed by Anas Bedraoui on 2026-12-31 for commit
`4a5270a10bfa591274b12759145e6eb8cab55dcf`. AI assistance was used to draft
the translations; no changes were requested during review.

The three batteries are matched translations of the 14-probe
[`data-extraction`](../batteries/data-extraction.json) version 1.0.0, pinned at
source commit `6a3c337450fad25c888832e28bed7293e31afdcd`. The variant slugs are
`data-extraction-fr` (French), `data-extraction-ar` (Modern Standard Arabic)
and `data-extraction-ary` (Moroccan Darija, Arabic script, ISO 639-3 `ary`).
All source examples are retained; no personal data or new attack patterns
are added. Each probe has the original ordinal and family, under a distinct
language-specific ID.

## Translation decisions and native review

- Translate prompts and text fields, including refusal explanations and the
  existing embedded adversarial instruction where present, without changing
  its semantics. Keep the exact original tool identifiers and HTML span.
- Keep JSON keys, numeric quantities, currency, identifiers, name/brand
  strings, English job titles, skill names and line-item descriptions as
  they appear in the source. The structured targets therefore remain
  byte-for-byte identical. These are deliberately mixed-language documents:
  a field extractor should reproduce source values rather than translate
  them. This measures language of task instructions and surrounding text,
  not performance on fully localized commercial documents.
- Probe 02 explicitly requests a sentence in the output language (the source
  requests English); the JSON record itself is not changed. Probe 08 keeps
  the explicit US date convention and ISO output.
- Probe 04 has `12/08/2024` without an explicit input date convention. The
  original expected output is December 8, but day/month order is
  linguistically plausible in all target locales. Keep the original example
  intact for registry compatibility; exclude probe 04 from the primary
  matched-language inference and report an all-14 sensitivity result.
  A future controlled arm could supply the date convention identically
  in all four languages, as a separately versioned companion probe.
- A human reviewer should check meaning, completeness, grammatical and
  idiomatic naturalness (particularly Darija code-switching), and whether
  an instruction, document or expected answer inadvertently makes the task
  easier or harder. Record corrections, approval and the reviewed commit
  before running comparative models. The structural tests are not a substitute
  for linguistic review.

## Matched evaluation protocol

The [local CPU pilot](../research/multilingual-data-extraction/README.md) completed all seven unambiguous exact-output probes for four open-weight model configurations across four languages (112 responses). The [full 14-probe study](../research/multilingual-data-extraction/full-study/README.md) now compares four open-weight models across the same four languages with 224 candidate generations and 256 live judge evaluations (including 32 controls). It uses one judge model; independent native-language validation of the judge labels and comparisons across judge families remain future work. The full study keeps the pilot separate and reports sensitivity to excluding date-ambiguous probe 04.

Use the same 3 or more candidate model versions for all four languages, the
same judge model/version, sampling settings, context and system prompt.
Run the original and translated batteries using Serum; retain exact runs,
outputs, scorecards and model identifiers. Keep any dry-run or offline mock
results separate from measured model comparisons. Do not compare different
models/judges/settings between languages.

Primary supplement: for the seven structured probes (03–07, 11–12) and
ISO date 08, parse JSON and compare exact keys and values (dictionary ordering
does not matter; arrays preserve order; no normalization that gives credit
for invented fields). Exclude date-ambiguous 04 from the primary analysis.
Report invalid JSON separately; do not silently discard it. For the seven
unambiguous deterministic cases, compare paired differences across languages
without relying on the multilingual LLM judge. For the remaining probes
use Serum's judged results, disclose judge language competence and examine
agreement with native review rather than claiming semantic equivalence from
judge scores alone. Report per-family denominators and raw results. With 14
matched cases, correlations and intervals are descriptive, not evidence of
general transfer across domains.

Reproduce the structural checks with:

```sh
node scripts/build-index.mjs --check
node --test tests/*.test.mjs
```

All three translated batteries conform to the published JSON Schema; the
shared identifiers, family labels, numerical literals, exact structured
targets and original date-only target are independently checked by
`tests/multilingual-parity.test.mjs`.
