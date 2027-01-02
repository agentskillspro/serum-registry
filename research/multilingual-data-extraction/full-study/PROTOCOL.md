# Full multilingual comparison: preregistered execution protocol

Research issue [#7](https://github.com/agentskillspro/serum-registry/issues/7).
This is a **prospective execution protocol**, not a completed result or a claim
of publication credit. Results will be added only after the complete matched
response and judge grids have been independently checked. The earlier
112-response exact-output pilot remains untouched.

## Design

- Same 14 probes in each of English, French, Modern Standard Arabic and Moroccan
  Darija, unchanged from the contributor-reviewed battery commit
  `4a5270a10bfa591274b12759145e6eb8cab55dcf`. Same probe order across model
  families (fixed random permutation, seed 20261231), no reference exposed to
  candidates.
- Four separately trained, open-weight, instruction-tuned model families
  (Gemma 3 1B, Qwen2.5 3B, Llama 3.2 3B, Ministral 3 3B). Quantized Q4_K_M
  GGUF weights pinned by repository revision and file; SHA-256 is recorded
  before any inference. They are compact local models, not frontier models.
  One complete greedy generation per cell (224 candidate outputs). No claim
  about stochastic trial-to-trial variability or wider population performance.
- All candidates use identical decoding settings: temperature 0, seed 42,
  top-p 1, maximum 384 output tokens, 4096 context. The model-native chat
  template is retained. Any truncation or failed generation is recorded,
  not replaced by a selected better response.
- Independently trained Phi-4-mini-instruct judge, with the **unmodified Serum
  CLI** pinned at `eb7b2a1879d3a912b291c89d612da4f9dac0a93a`.
  `serum compare --responses ... --judge ollama/phi4-mini-judge` replays
  the saved candidate responses and calls the live local judge, exactly
  preserving the Serum examiner prompt and scoring logic. A loopback
  compatibility proxy supplies the required Ollama readiness route and passes
  chat requests to llama.cpp, forcing temperature 0, seed 42, top-p 1 and
  256 output tokens. The unmodified request and actual forwarded request,
  response, status and latency are logged.
- Primary assessment: Serum AQ and its two components, ranking stability
  (pairwise reversals and tied ranks), mean changes with paired ordinal-level
  bootstrap intervals, and per-family descriptive scores. AQ is not a
  calibrated measure of cross-language scientific ability: its literal
  component uses an intentionally English-only stopword list. Compare
  judge-only and exact-output measures separately. Probe 04 ambiguity is
  retained and reported; repeat primary summaries excluding it.
- Independent objective checks on the seven unambiguous exact-output probes
  from the pilot; controls include reference vs near-miss answers (four
  matched ordinals × four languages). These detect, but do not eliminate,
  grading bias. Native-language human verification of judgment labels is
  **not** supplied by the automated controls and remains a distinct review step.

## Reproduction

Run from this folder in the registry checkout, with a Linux x86-64 CPU and at
least 8 GB free RAM and space for each pinned model. Each script downloads only
one model at a time; no weights are committed. Use a temporary directory
outside the repository for outputs.

```bash
D="$PWD"
OUT=/tmp/serum-full-results
TOOLS=/tmp/serum-full-tools
bash install-llama.sh "$TOOLS"
bash install-serum.sh "$TOOLS"
for model in gemma3-1b qwen2.5-3b llama3.2-3b ministral3-3b; do
  bash run-model.sh "$model" "$OUT" "$TOOLS"
done
python prepare_replays.py "$OUT"
for language in en fr ar ary; do
  bash run-judge.sh "$language" "$OUT" "$TOOLS" "$TOOLS/serum"
done
python analyze.py "$OUT"
```

Only public battery inputs and reference outputs are used. Provider keys and
network APIs are not required for inference. The compatibility endpoint binds
to loopback only. Record exact raw output and judge response on every call,
including errors; do not label an incomplete run a full study.
