export const MAX_ATTENTION_RULES = 20;
export const MAX_ATTENTION_BONUS = 30;
export const MAX_ATTENTION_NAME = 60;
export const MAX_ATTENTION_CRITERIA = 500;

export interface AttentionRule {
  id: string;
  name: string;
  criteria: string;
  bonus: number;
  dailyFlash: boolean;
  enabled: boolean;
}

export interface AttentionRulesSettings {
  version: string | null;
  rules: AttentionRule[];
}

export interface AttentionRulesAdmin extends AttentionRulesSettings {
  csrf: string;
}
