import { pointModels, stub } from "../../../tests/setup.ts";
import assert from "node:assert/strict";
import { after, test } from "node:test";
import { closeDb, sql } from "@aihot/backend/db";
import { upsertMaterial } from "@aihot/backend/content/materials";
import { loadAnalyzeInput } from "@aihot/backend/editorial/input";
import { publishArticle } from "@aihot/backend/publication/publish";
import { attentionEditorial } from "../backend/editorial.ts";
import type { AttentionRule } from "../backend/rules.ts";

const date = new Date("2026-11-26T02:00:00Z");
const window = { start: new Date("2026-11-26T00:00:00Z"), end: new Date("2026-11-27T00:00:00Z") };
const quote = "我是第一批被取消 Chat 模式并入 Work 的 Pro 用户。";
const brief = "有 Pro 用户报告其 Chat 模式入口已并入 Work。";
const base: AttentionRule = { id: "workflow", name: "工作流变化", criteria: "具体产品工作流变化", bonus: 10, dailyFlash: true, enabled: true };
const rules: AttentionRule[] = [
  base,
  { ...base, id: "mode", bonus: 15, dailyFlash: false },
  { ...base, id: "unsupported", bonus: 30 },
  { ...base, id: "verbatim", bonus: 8 },
  { ...base, id: "disabled", bonus: 30, enabled: false },
];

let calls = 0;
const provider = await stub((_hit, req) => {
  calls++;
  const { messages } = JSON.parse(req.body);
  const input = JSON.parse(messages.at(-1).content);
  assert.deepEqual(input.rules.map((rule: { id: string }) => rule.id), ["workflow", "mode", "unsupported", "verbatim"]);
  assert.ok(JSON.stringify(input.material).includes(quote));
  const matches = [
    { id: "workflow", evidence: quote, brief },
    { id: "mode", evidence: quote },
    { id: "unsupported", evidence: "OpenAI 已宣布全量取消 Chat 模式。" },
    { id: "verbatim", evidence: quote, brief: quote },
    { id: "disabled", evidence: quote },
  ];
  return { choices: [{ message: { content: JSON.stringify({ matches }) } }], usage: { prompt_tokens: 10, completion_tokens: 10, total_tokens: 20 } };
});
pointModels(provider.url);

after(async () => {
  await provider.close();
  await closeDb();
});

async function saveRules(next: AttentionRule[]) {
  const value = sql.json({ version: null, rules: next.map((rule) => ({ ...rule })) });
  await sql`INSERT INTO settings (key, value) VALUES ('attention-rules.rules', ${value})
    ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value`;
}

test("attention uses active rules and grounded quotes, then retires flashes when their rule or current analysis changes", async () => {
  await sql`INSERT INTO sources (id, name, kind, tier, participation_mode)
    VALUES ('attention-fixture', '测试论坛', 'rss', 'T2', 'editorial')`;
  const { articleId } = await upsertMaterial({
    sourceId: "attention-fixture", url: "https://example.com/attention-fixture", title: "聊聊这次更新",
    bodyText: `${quote} 合并之后可选择的模型和以前不同。`, bodyStatus: "ok", discoveredAt: date, publishedAt: date, via: "fetch",
  });
  const input = (await loadAnalyzeInput(articleId))!;
  assert.equal(await attentionEditorial.editorialAttention(input, {}), null);
  assert.equal(calls, 0);

  await saveRules(rules);
  const outcome = (await attentionEditorial.editorialAttention(input, {}))!;
  assert.equal(calls, 1);
  assert.equal(outcome.bonus, 15);
  assert.deepEqual(outcome.details.map(({ id, evidence, brief }) => [id, evidence, brief]), [
    ["workflow", quote, brief], ["mode", quote, null], ["verbatim", quote, null],
  ]);
  assert.equal(outcome.receiptIds.length, 1);
  const output = sql.json({ attention: { bonus: outcome.bonus, details: outcome.details } });
  const [analysis] = await sql<{ id: number }[]>`
    INSERT INTO analyses (article_id, input_revision, origin, relevance, title_zh, summary_zh, score, selected, output)
    VALUES (${articleId}, 1, 'model', 'pass', '测试标题', '测试摘要', 3, false, ${output}) RETURNING id`;
  await publishArticle(articleId, { now: date });
  const [candidate] = await attentionEditorial.dailyFlashCandidates(window);
  assert.deepEqual(candidate, { articleId, analysisId: analysis!.id, title: brief, priority: 10 });

  await saveRules(rules.map((rule) => rule.id === base.id ? { ...rule, criteria: "不同的关注条件" } : rule));
  assert.deepEqual(await attentionEditorial.dailyFlashCandidates(window), []);
  await saveRules(rules.map((rule) => rule.id === base.id ? { ...rule, enabled: false } : rule));
  assert.deepEqual(await attentionEditorial.dailyFlashCandidates(window), []);
  await saveRules(rules);
  await sql`
    INSERT INTO analyses (article_id, input_revision, origin, relevance, title_zh, summary_zh, score, selected)
    VALUES (${articleId}, 1, 'model', 'pass', '新分析标题', '新分析摘要', 3, false)`;
  await publishArticle(articleId, { now: date });
  assert.deepEqual(await attentionEditorial.dailyFlashCandidates(window), []);
});
