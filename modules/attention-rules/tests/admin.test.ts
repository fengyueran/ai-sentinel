import "../../../tests/setup.ts";
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { after, test } from "node:test";
import Fastify from "fastify";
import { config } from "@aihot/backend/config";
import { closeDb, sql } from "@aihot/backend/db";
import attentionRules from "../server.ts";

after(closeDb);

test("only admins with CSRF can save validated attention rules without overwriting newer edits", async () => {
  const app = Fastify();
  attentionRules.http!(app);
  const url = "/api/admin/attention-rules";
  const original = { devAdmin: config.devAdmin, environmentName: config.environmentName };
  config.devAdmin = null;
  const rule = { id: randomUUID(), name: "工作流变化", criteria: "明确报告可用功能的变化", bonus: 10, dailyFlash: true, enabled: true };
  const payload = { version: null, rules: [rule] };
  try {
    assert.equal((await app.inject(url)).statusCode, 401);
    assert.equal((await app.inject({ method: "PUT", url, payload })).statusCode, 401);
    config.devAdmin = { displayName: "规则管理员" };
    config.environmentName = "development";
    const loaded = await app.inject(url);
    assert.equal(loaded.statusCode, 200);
    assert.equal(loaded.headers["cache-control"], "no-store");
    assert.deepEqual(loaded.json(), { version: null, rules: [], csrf: "dev" });
    assert.equal((await app.inject({ method: "PUT", url, payload })).statusCode, 403);
    const put = (body: unknown) => app.inject({ method: "PUT", url, headers: { "x-csrf-token": "dev", "content-type": "application/json" }, payload: JSON.stringify(body) });
    assert.equal((await put({ ...payload, rules: [{ ...rule, bonus: 31 }] })).statusCode, 400);
    assert.equal((await put({ ...payload, rules: [rule, rule] })).statusCode, 400);
    const saved = await put(payload);
    assert.equal(saved.statusCode, 200);
    assert.deepEqual(saved.json().rules, [rule]);
    assert.equal((await put({ version: null, rules: [] })).statusCode, 409);
    const removed = await put({ version: saved.json().version, rules: [] });
    assert.equal(removed.statusCode, 200);
    assert.deepEqual((await app.inject(url)).json().rules, []);
    assert.equal((await sql`SELECT 1 FROM audit_log WHERE action = 'attention-rules.update'`).length, 2);
  } finally {
    Object.assign(config, original);
    await app.close();
  }
});
