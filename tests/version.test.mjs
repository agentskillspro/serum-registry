import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

test("the schema and index builder agree on battery versions", (t) => {
  const cwd = mkdtempSync(join(tmpdir(), "serum-version-"));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  mkdirSync(join(cwd, "batteries"));
  const schema = JSON.parse(readFileSync(new URL("../schema/battery.schema.json", import.meta.url), "utf8"));
  const pattern = new RegExp(schema.properties.version.pattern);
  const script = fileURLToPath(new URL("../scripts/build-index.mjs", import.meta.url));
  const demo = JSON.parse(readFileSync(new URL("../batteries/demo.json", import.meta.url), "utf8"));

  for (const [version, valid] of [
    ["1.0.0", true], ["0.2.0", true], ["1.2.3-rc.1", true],
    ["1.0", false], ["v2", false], ["latest", false], ["1.2.3-rc..1", false],
  ]) {
    writeFileSync(join(cwd, "batteries/demo.json"), JSON.stringify({ ...demo, version }));
    const result = spawnSync(process.execPath, [script], { cwd, encoding: "utf8" });
    assert.equal(result.status, valid ? 0 : 1, version);
    if (!valid) assert.equal(result.stderr.trim(), `demo.json: version "${version}" must be SemVer, for example 1.0.0`);
    assert.equal(pattern.test(version), valid, version);
  }
});
