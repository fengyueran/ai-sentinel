import { useState, type FormEvent } from "react";
import { useLoaderData } from "react-router";
import { SITE } from "@aihot/site";
import { adminPageGet, GRAY_HEADERS } from "@aihot/web/lib/admin.server";
import { useAdminAction } from "@aihot/web/features/admin/action";
import { Toaster } from "@aihot/web/features/admin/toast";
import { AdminPage, Button, ButtonLink, Card, Empty, Field, Input, Textarea } from "@aihot/web/features/admin/ui";
import {
  MAX_ATTENTION_BONUS, MAX_ATTENTION_CRITERIA, MAX_ATTENTION_NAME, MAX_ATTENTION_RULES,
  type AttentionRule, type AttentionRulesAdmin, type AttentionRulesSettings,
} from "../contracts.ts";

const API = "/api/admin/attention-rules";

export function loader({ request }: { request: Request }) {
  return adminPageGet<AttentionRulesAdmin>(request, API);
}

export const headers = () => ({ ...GRAY_HEADERS, "X-Robots-Tag": "noindex, nofollow" });
export const meta = () => [{ title: `关注规则 · ${SITE.name} 后台` }];

function newRule(): AttentionRule {
  const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (byte) => byte.toString(16).padStart(2, "0")).join("");
  return { id, name: "", criteria: "", bonus: 0, dailyFlash: false, enabled: true };
}

function RuleCard({ rule, index, onChange, onRemove }: {
  rule: AttentionRule; index: number; onChange: (patch: Partial<AttentionRule>) => void; onRemove: () => void;
}) {
  return (
    <Card title={rule.name.trim() || `新规则 ${index + 1}`} right={<Button size="sm" tone="ghost" onClick={onRemove}>删除规则</Button>}>
      <div className="grid gap-4">
        <div className="grid gap-4 sm:grid-cols-[minmax(0,1fr)_190px]">
          <Field label="规则名称">
            <Input aria-label="规则名称" value={rule.name} maxLength={MAX_ATTENTION_NAME} onChange={(event) => onChange({ name: event.target.value })} required />
          </Field>
          <Field label="精选加分" hint={`0 至 ${MAX_ATTENTION_BONUS} 分，保留原始 AI 评分`}>
            <Input aria-label="精选加分" type="number" min={0} max={MAX_ATTENTION_BONUS} step={1} value={rule.bonus}
              onChange={(event) => onChange({ bonus: Number(event.target.value) })} required />
          </Field>
        </div>
        <Field label="关注范围">
          <Textarea
            aria-label="关注范围"
            value={rule.criteria}
            maxLength={MAX_ATTENTION_CRITERIA}
            placeholder="例如：Codex 或 ChatGPT 的模式入口、可用模型或具体工作流发生变化"
            onChange={(event) => onChange({ criteria: event.target.value })}
            required
          />
        </Field>
        <div className="flex flex-wrap gap-x-5 gap-y-3 text-ui-label-lg text-ink-2">
          <label className="flex items-center gap-2"><input type="checkbox" checked={rule.enabled} onChange={(event) => onChange({ enabled: event.target.checked })} />启用</label>
          <label className="flex items-center gap-2"><input type="checkbox" checked={rule.dailyFlash} onChange={(event) => onChange({ dailyFlash: event.target.checked })} />未达精选门槛时可进入日报快讯</label>
        </div>
      </div>
    </Card>
  );
}

function RuleEditor({ settings }: { settings: AttentionRulesAdmin }) {
  const { run, busy } = useAdminAction(settings.csrf);
  const [rules, setRules] = useState(settings.rules);
  const dirty = JSON.stringify(rules) !== JSON.stringify(settings.rules);
  function save(event: FormEvent) {
    event.preventDefault();
    void run<AttentionRulesSettings>("PUT", API, { version: settings.version, rules }, { success: "关注规则已保存" });
  }
  return (
    <form onSubmit={save} className="space-y-4">
      <fieldset disabled={busy} className="min-w-0 space-y-4">
        {!rules.length && <Empty>还没有配置关注规则</Empty>}
        {rules.map((rule, index) => (
          <RuleCard key={rule.id} rule={rule} index={index}
            onChange={(patch) => setRules((current) => current.map((item) => item.id === rule.id ? { ...item, ...patch } : item))}
            onRemove={() => setRules((current) => current.filter((item) => item.id !== rule.id))}
          />
        ))}
        <div className="flex flex-wrap items-center gap-2">
          <Button onClick={() => setRules((current) => [...current, newRule()])} disabled={rules.length >= MAX_ATTENTION_RULES}>添加规则</Button>
          <Button type="submit" tone="primary" disabled={!dirty} busy={busy}>保存规则</Button>
          {dirty && <span className="text-ui-caption-lg text-ink-3">有未保存的修改</span>}
        </div>
      </fieldset>
    </form>
  );
}

export default function AttentionRulesPage() {
  const settings = useLoaderData<typeof loader>();
  return (
    <AdminPage title="关注规则"
      subtitle="按原文判断资讯是否命中。命中多条时采用最高加分。保存后应用于之后的内容评估和日报编排。"
      actions={<ButtonLink to="/admin/content" size="sm">内容诊断</ButtonLink>}>
      <RuleEditor key={settings.version ?? "initial"} settings={settings} />
      <Toaster />
    </AdminPage>
  );
}
