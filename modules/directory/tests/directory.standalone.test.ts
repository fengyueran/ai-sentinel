import assert from "node:assert/strict";
import { test } from "node:test";
import { loadDirectory } from "../backend/read.ts";

test("directory loads rated AI sources (1★~5★) and Top 10 priority portals with direct URLs", async () => {
  const data = await loadDirectory();
  assert.equal(data.totalRecords, 926);
  assert.equal(data.entries.length, 926);
  assert.equal(data.ratedCount, 926);
  assert.equal(data.starCounts["0"] ?? 0, 0);
  assert.equal(data.starCounts["1"], 6);
  assert.equal(data.starCounts["2"], 104);
  assert.equal(data.starCounts["3"], 431);
  assert.equal(data.starCounts["4"], 341);
  assert.equal(data.starCounts["5"], 44);
  for (const entry of data.entries) {
    assert.ok(entry.stars >= 1, `entry ${entry.id} has stars ${entry.stars} < 1`);
    assert.ok(entry.author && entry.author.length > 0, `entry ${entry.id} has empty author`);
    assert.ok(entry.description && entry.description.length > 0, `entry ${entry.id} has empty description`);
  }
  assert.ok(data.directUrlCount >= 700);
  assert.equal(data.topPortals.length, 10);
  for (const portal of data.topPortals) {
    assert.ok(portal.url.startsWith("http"), `portal #${portal.rank} has URL ${portal.url}`);
    assert.equal(portal.stars, 5);
    assert.ok(portal.author && portal.author.length > 0, `portal #${portal.rank} has empty author`);
    assert.ok(portal.description && portal.description.length > 0, `portal #${portal.rank} has empty description`);
  }
  assert.ok(data.categories.length >= 10);
});
