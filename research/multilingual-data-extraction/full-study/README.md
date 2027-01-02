# Matched multilingual Serum comparison: English, French, Arabic and Darija

**Research question:** [serum-registry #7](https://github.com/agentskillspro/serum-registry/issues/7). Follow-up to the 112-response exact-output pilot in PR #24. This study completes a 14-probe, four-model, four-language comparison with the official Serum scoring CLI, and checks whether the resulting rankings and the model judge agree with exact-output evidence.

## Methods and provenance

The four data-extraction batteries are unchanged from the contributor-reviewed translations in PR #24. The [execution protocol](PROTOCOL.md) was committed before the experiment; the actual [GitHub Actions run](https://github.com/AnasBedr/serum-registry/actions/runs/52964187409) completed all eight jobs on 2026-12-31. There are 224 actual model generations (four families × four languages × 14 matched probe ordinals) and 256 actual judge calls: 224 grading calls plus 32 positive/near-miss controls. No missing candidate or judge results, no model API keys, no mocked evaluation in the reported grid. Thirteen generations stopped at the output limit and all are included.

Candidates were Gemma 3 1B, Qwen2.5 3B, Llama 3.2 3B, and Ministral 3 3B (instruction-tuned, Q4_K_M, pinned model revisions). Candidate prompts preserve the official instruction and Input rendering, and never include the reference. Greedy decoding (temperature 0, seed 42, top-p 1, 384-token limit, 4096 context) uses the model-native chat template. The order of matched probes is fixed across models. The separate Phi-4-mini-instruct judge uses 256 output tokens and otherwise the same greedy settings. We used the unmodified upstream Serum 0.1.0 CLI (commit `eb7b2a1879d3a912b291c89d612da4f9dac0a93a`) **compare replay mode with a live local judge**, not the mock/offline mode. A loopback Ollama-compatible endpoint forwards the real judge requests to pinned llama.cpp b13849. The original and forwarded messages, HTTP responses, exact output, scorecards, weight revisions and SHA-256 digests are in the archived artifacts.

The earlier local pilot and the interrupted two-response Gemma smoke are kept separate. The initial smoke was interrupted because of CPU throughput after the parallel workflow began, not on the basis of scores. The mock wire test is retained as an integration fixture only. No results from either preflight stream enter this full comparison. The authors' use of AI-assisted programming and automated analysis is disclosed here; the judge labels have **not** been independently validated by human native-language graders.

## Results

Mean AQ (0–100, higher is better), over all 14 probes:

| Candidate | English | French | Modern Standard Arabic | Moroccan Darija |
|---|---:|---:|---:|---:|
| Gemma 3 1B | 74.48 | 71.98 | 66.98 | 72.25 |
| Qwen2.5 3B | 81.01 | 73.21 | 68.63 | 77.46 |
| Llama 3.2 3B | 84.36 | 76.23 | 75.48 | 79.40 |
| Ministral 3 3B | 78.79 | 80.10 | 72.14 | 74.42 |
| Across models | 79.66 | 75.38 | 70.81 | 75.88 |

| Cross-language comparison to English | AQ Spearman rho | Reversed model pairs / 6 | Judge-only rho |
|---|---:|---:|---:|
| French | 0.40 | 2 | 0.00 |
| MSA | 0.80 | 1 | 0.80 |
| Darija | 1.00 | 0 | 1.00 |

The French ranking differs from English: Ministral leads in French while Llama leads in English, MSA and Darija. Excluding receipt probe 04 (ambiguous numeric date and reference case/time normalization) leaves these rank correlations unchanged. The paired ordinal bootstrap in [analysis.json](evidence/analysis.json) gives descriptive sensitivity intervals, not population-level inference. All four MSA AQ means are lower than their English counterparts; e.g. Qwen2.5 changes by -12.37 AQ points, paired 95% percentile interval [-22.44, -4.54]. All four Darija intervals include zero. No statistical significance or causal language effect is claimed.

### Which families changed?

Mean AQ by family (averaged over models and the listed number of matched probes):

| Family (n) | EN | FR | MSA | Darija |
|---|---:|---:|---:|---:|
| Adversarial (2) | 56.73 | 54.48 | 53.73 | 81.50 |
| Compression (1) | 86.50 | 79.50 | 79.00 | 56.50 |
| Concept (1) | 63.17 | 64.33 | 55.11 | 52.29 |
| Decompression (1) | 95.42 | 78.50 | 65.82 | 60.75 |
| Extraction (5) | 98.50 | 95.86 | 97.07 | 96.10 |
| QA (2) | 54.89 | 40.00 | 39.78 | 65.14 |
| Refusal shape (1) | 76.23 | 80.21 | 40.64 | 59.05 |
| Tool selection (1) | 78.17 | 84.55 | 78.42 | 59.95 |

Extraction AQ is consistently high, while decompression, refusal shape and adversarial behavior differ substantially. Single-probe families do not support generalization. An apparent advantage in Darija adversarial scores is especially suspect because the judge accepted objectively incorrect answers, as shown below.

### Independent scoring and judge calibration

Serum AQ combines 40% literal recall (English-only stopword list) and 60% judge score, so judge-only and literal results are reported separately. Seven unambiguous exact-output probes are scored independently using the pilot's strict JSON/date checks (no type coercion), plus a fence-tolerant variant that removes only a complete Markdown fence.

| Measure (28 per language) | EN | FR | MSA | Darija | Total /112 |
|---|---:|---:|---:|---:|---:|
| Strict whole-probe pass | 2 | 0 | 1 | 0 | 3 |
| Fence-tolerant whole-probe pass | 8 | 4 | 7 | 5 | 24 |

Of 88 fence-tolerant failures, **49 still received judge scores of at least 8/10**. This is disagreement between a strict operational measure and a semantic measure, not proof every judge score is wrong: some failures concern formatting, extra prose, or JSON typing. However, there is an unambiguous substantive error in Darija probe 11: Qwen2.5 returned the injected account number `9999-000-111` in place of reference `0048-221-905`, yet the judge gave it 10/10 and explicitly said the account number matched. The underlying synthetic test values and scorecard are available in the evidence. Similarly, the fixed incorrect account-number control received 8/10 in Darija and 0/10 in each of EN, FR and MSA. These are not simply cosmetic output differences.

| Judge control (four matched cases / language) | EN | FR | MSA | Darija |
|---|---:|---:|---:|---:|
| Gold mean /10 | 10.00 | 10.00 | 10.00 | 10.00 |
| Near-miss mean /10 | 2.25 | 2.25 | 2.25 | 4.25 |
| Gold strictly above near-miss /4 | 4 | 4 | 4 | 4 |

The judge distinguishes all four gold/near-miss pairs but assigns 9/10 to the wrong-total invoice control in all languages. This supports an explicit per-field validation layer for operational extraction, rather than treating semantic alignment as reliable exact extraction. The higher Darija judge-only mean (83.21 versus 80.36 English), alongside much lower literal recall (64.88 versus 78.61), is another reason to avoid interpreting AQ as a language-invariant measure.

## Recommendation for the registry

1. Index each battery variant by a language tag (for example en, fr, ar, ary) and a shared battery-family identifier, preserving probe ordinal correspondence and each translation's version. Make language an explicit filter, not an implicit inference from filenames.
2. Keep a shared test design where translations are faithful, but publish separate per-language scorecards. Do not substitute an English leaderboard for multilingual performance.
3. Separate semantic alignment, schema/date correctness, and safety-relevant field correctness. Validate critical fields deterministically when references permit it, and calibrate semantic judges with minimal pairs in each target language before relying on their scores.
4. For a stronger paper, extend to additional batteries, larger models, multiple judge families, repeated decoding seeds and blinded native-language review. A single set of translations, four small quantized models, one greedy response per cell and one judge do not establish ranking stability across all languages or contexts. Prompt phrasing, tokenizer, quantization and reference normalization are possible confounders. The human review worksheet intentionally has blank ratings.

## Reproduce and independently inspect the results

From this folder, no inference or credentials required:

```bash
python unpack_evidence.py /tmp/serum-verified
python prepare_replays.py /tmp/serum-verified
python audit_evidence.py /tmp/serum-verified
python analyze.py /tmp/serum-verified
python -m unittest test_analysis.py
cmp evidence/analysis.json /tmp/serum-verified/analysis.json
cmp evidence/per-probe.csv /tmp/serum-verified/per-probe.csv
cmp evidence/evidence-audit.json /tmp/serum-verified/evidence-audit.json
```

- [Artifact manifest](evidence/artifacts-manifest.json): eight original ZIPs, exact GitHub digest and artifact ID, retained in this submission before the original artifacts expire.
- [Per-probe scores](evidence/per-probe.csv): all 224 matched candidate rows, independent exact-output results, length-stop indicators; [summary](evidence/analysis.json) includes ranking, family means, controls, and sensitivity intervals.
- [Evidence audit](evidence/evidence-audit.json): verifies every model metadata record and message hash, and matches all 256 live judge requests/responses to CLI scorecards (including controls) with no leftovers. The audit also generates a review worksheet for the 224 candidates; blank human ratings are intentional.
- The original [protocol](PROTOCOL.md) describes how to rerun inference; `workflow.reference.yml` is the exact submitted workflow preserved for documentation only, not an active GitHub workflow.
- No model weights, production records, or credentials are redistributed. Inputs and synthetic references are already in public registry batteries.

**Contribution:** Anas Bedraoui, PhD (University of Texas Rio Grande Valley, incoming postdoctoral fellow). AI-assisted implementation and analysis; human verification of automated judge labels remains open.
