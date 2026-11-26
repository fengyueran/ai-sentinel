import { randomUUID } from "node:crypto";
import { z } from "zod";
import { audit, Conflict } from "@aihot/backend/audit";
import { sql } from "@aihot/backend/db";
import {
  MAX_ATTENTION_BONUS, MAX_ATTENTION_CRITERIA, MAX_ATTENTION_NAME, MAX_ATTENTION_RULES,
  type AttentionRule, type AttentionRulesSettings,
} from "../contracts.ts";

export type { AttentionRule } from "../contracts.ts";

const KEY = "attention-rules.rules";
const empty: AttentionRulesSettings = { version: null, rules: [] };
const settingsSchema = z.strictObject({
  version: z.uuid().nullable(),
  rules: z.array(z.strictObject({
    id: z.string().regex(/^[a-z0-9_-]{1,64}$/),
    name: z.string().trim().min(1, "请输入规则名称").max(MAX_ATTENTION_NAME),
    criteria: z.string().trim().min(1, "请输入关注范围").max(MAX_ATTENTION_CRITERIA),
    bonus: z.number().int().min(0).max(MAX_ATTENTION_BONUS),
    dailyFlash: z.boolean(),
    enabled: z.boolean(),
  })).max(MAX_ATTENTION_RULES).refine((rules) => new Set(rules.map((rule) => rule.id)).size === rules.length, "规则 ID 重复"),
});

export async function loadAttentionSettings(): Promise<AttentionRulesSettings> {
  const [row] = await sql<{ value: unknown }[]>`SELECT value FROM settings WHERE key = ${KEY}`;
  return row ? settingsSchema.parse(row.value) : empty;
}

export async function loadAttentionRules(): Promise<AttentionRule[]> {
  return (await loadAttentionSettings()).rules;
}

export async function saveAttentionSettings(input: unknown, actor: string): Promise<AttentionRulesSettings> {
  const { version, rules } = settingsSchema.parse(input);
  return sql.begin(async (tx) => {
    // The first save must lock a row too, so two editors cannot both overwrite an empty document.
    await tx`INSERT INTO settings (key, value, updated_by) VALUES (${KEY}, ${tx.json(empty as never)}, ${actor})
             ON CONFLICT (key) DO NOTHING`;
    const [row] = await tx<{ value: unknown }[]>`SELECT value FROM settings WHERE key = ${KEY} FOR UPDATE`;
    const before = settingsSchema.parse(row?.value);
    if (JSON.stringify(before.rules) === JSON.stringify(rules)) return before;
    if (before.version !== version) throw new Conflict("关注规则已有更新，请刷新后再编辑");
    const after = { version: randomUUID(), rules };
    await tx`UPDATE settings SET value = ${tx.json(after as never)}, updated_by = ${actor}, updated_at = now() WHERE key = ${KEY}`;
    await audit(actor, "attention-rules.update", KEY, null, before, after, { db: tx });
    return after;
  });
}
