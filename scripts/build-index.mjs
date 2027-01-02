#!/usr/bin/env node
// Validate every battery in batteries/ and (re)write index.json.
//   node scripts/build-index.mjs          # write index.json
//   node scripts/build-index.mjs --check  # fail if index.json is stale or a battery is invalid
import { readdirSync, readFileSync, writeFileSync } from "node:fs";

const schema = JSON.parse(readFileSync(new URL("../schema/battery.schema.json", import.meta.url), "utf8"));
const versionPattern = new RegExp(schema.properties.version.pattern);
const FAMILIES = new Set(["compression", "decompression", "qa", "concept", "extraction", "adversarial", "refusal_shape", "tool_selection", "general"]);
const errors = [];
const entries = [];

for (const file of readdirSync("batteries").filter((f) => f.endsWith(".json")).sort()) {
  const name = file.replace(/\.json$/, "");
  let b;
  try {
    b = JSON.parse(readFileSync(`batteries/${file}`, "utf8"));
  } catch (e) {
    errors.push(`${file}: invalid JSON (${e.message})`);
    continue;
  }
  const err = (m) => errors.push(`${file}: ${m}`);
  if (!/^[a-z0-9][a-z0-9_-]*$/.test(name)) err("file name must be lowercase letters, digits, - or _");
  if (typeof b.name !== "string" || !b.name.trim()) err('missing "name"');
  if (typeof b.version !== "string" || !b.version.trim()) err('missing "version"');
  else if (!versionPattern.test(b.version)) err(`version "${b.version}" must be SemVer, for example 1.0.0`);
  if (!Array.isArray(b.probes) || b.probes.length === 0) err("needs at least one probe");
  const ids = new Set();
  for (const [i, p] of (b.probes ?? []).entries()) {
    const at = `probe ${p?.id ?? `#${i + 1}`}`;
    for (const k of ["id", "instruction", "expected_output"]) if (typeof p?.[k] !== "string" || !p[k].trim()) err(`${at}: missing "${k}"`);
    if (ids.has(p.id)) err(`${at}: duplicate id`);
    ids.add(p.id);
    if (p.family !== undefined && !FAMILIES.has(p.family)) err(`${at}: unknown family "${p.family}"`);
  }
  entries.push({
    name,
    title: b.name,
    version: b.version,
    vertical: b.vertical ?? null,
    description: b.description ?? null,
    probes: b.probes?.length ?? 0,
  });
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}
const index = JSON.stringify({ format: "serum.registry/v1", batteries: entries }, null, 2) + "\n";
if (process.argv.includes("--check")) {
  let current;
  try {
    current = readFileSync("index.json", "utf8");
  } catch (e) {
    console.error(
      e.code === "ENOENT"
        ? "index.json is missing: run node scripts/build-index.mjs and commit the result"
        : `could not read index.json: ${e.message}`,
    );
    process.exit(1);
  }
  if (current !== index) {
    console.error("index.json is stale: run `node scripts/build-index.mjs` and commit the result");
    process.exit(1);
  }
  console.log(`ok: ${entries.length} batteries`);
} else {
  writeFileSync("index.json", index);
  console.log(`wrote index.json (${entries.length} batteries)`);
}
