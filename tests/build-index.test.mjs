import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const script = fileURLToPath(new URL("../scripts/build-index.mjs", import.meta.url));
const probe = { id: "demo-01", instruction: "Repeat hello", expected_output: "hello" };
const battery = { name: "Demo", version: "1.0.0", probes: [probe] };

function fixture(t, data = battery, filename = "demo.json") {
  const cwd = mkdtempSync(join(tmpdir(), "serum-index-"));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  mkdirSync(join(cwd, "batteries"));
  writeFileSync(join(cwd, "batteries", filename), typeof data === "string" ? data : JSON.stringify(data));
  return {
    index: join(cwd, "index.json"),
    run: (...args) => spawnSync(process.execPath, [script, ...args], { cwd, encoding: "utf8" }),
  };
}

test("builds an index for a single probe without a vertical", (t) => {
  const { run, index } = fixture(t);
  const result = run();
  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(readFileSync(index, "utf8")), {
    format: "serum.registry/v1",
    batteries: [
      { name: "demo", title: "Demo", version: "1.0.0", vertical: null, description: null, probes: 1 },
    ],
  });
});

for (const [reason, data, filename = "demo.json"] of [
  ["invalid JSON", "{"],
  ["file name must be lowercase", battery, "Bad.json"],
  ['missing "version"', { ...battery, version: undefined }],
  ["needs at least one probe", { ...battery, probes: [] }],
  ['missing "expected_output"', { ...battery, probes: [{ ...probe, expected_output: undefined }] }],
  ["duplicate id", { ...battery, probes: [probe, probe] }],
  ['unknown family "trivia"', { ...battery, probes: [{ ...probe, family: "trivia" }] }],
]) {
  test(`reports the file and reason for ${reason}`, (t) => {
    const { run } = fixture(t, data, filename);
    const result = run();
    assert.equal(result.status, 1);
    assert.ok(result.stderr.startsWith(`${filename}: `), result.stderr);
    assert.ok(result.stderr.includes(reason), result.stderr);
  });
}

test("--check rejects a stale index without overwriting it", (t) => {
  const { run, index } = fixture(t);
  writeFileSync(index, "{}");
  const result = run("--check");
  assert.equal(result.status, 1);
  assert.match(result.stderr, /index\.json is stale/);
  assert.equal(readFileSync(index, "utf8"), "{}");
});

test("--check accepts a freshly generated index", (t) => {
  const { run } = fixture(t);
  assert.equal(run().status, 0);
  const result = run("--check");
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout.trim(), "ok: 1 batteries");
});
