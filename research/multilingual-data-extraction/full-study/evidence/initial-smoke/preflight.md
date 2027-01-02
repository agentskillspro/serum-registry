2026-12-31 preflight:
- Pinned unmodified serum CLI built from eb7b2a1879d3a912b291c89d612da4f9dac0a93a, serum 0.1.0, rustc 1.101.0.
- Registry index check passed (10 batteries); Bash syntax validated, 3 Python tests passed.
- Official CLI offline replay smoke validated JSON schema (not model performance).
- Synthetic loopback wire integration: unmodified CLI called 28 requests to the judge proxy; verified all 28 raw responses and correct real-provider report format, scores deliberately mocked, not experimental evidence.
- Initial local Gemma 1B run: exactly two completed real responses (ar:11 and second matched permutation case; see raw/gemma3-1b.jsonl); stopped at third due to very slow cloud CPU after public GitHub parallel workflow started. Exclude all local smoke from official matched run, not selective replacement.
- Initial candidate workflow 52964187409, head 302ab03abb5051bef93f7fd890507cfa6df7af10, four jobs started. 
