from pathlib import Path
root = Path("/mnt/data/eta-upgrade/ETA-ablate-drop-api-idempotency")
out = Path("/mnt/data/eta-upgrade/ETA-ablate-drop-api-idempotency/apps/web/src/components/workspace/execution-analytics.ts")
out.write_text('''import type { Agent, ChatMessage } from "@/queries/chat";

export interface ModelUsage {
  model: string;
  inputTokens: number;
  outputTokens: number;
  /** USD per 1M tokens. Supply only from a trusted model-price catalog. */
  inputUsdPerMillion: number;
  outputUsdPerMillion: number;
  /** Optional cache-read tokens, priced at the provider's cache-read rate. */
  cachedInputTokens?: number;
  cacheReadUsdPerMillion?: number;
}

export interface ExecutionAnalytics {
  agents: number;
  activeAgents: number;
  messages: number;
  activeReplies: number;
  completedReplies: number;
  failedReplies: number;
  totalTokens: number | null;
  estimatedCostUsd: number | null;
  costCoverage: "available" | "partial" | "unavailable";
}

export interface OptimizationRecommendation {
  id: "model-routing" | "caching" | "batching" | "token-efficiency";
  title: string;
  detail: string;
  priority: "low" | "medium" | "high";
}

/**
 * Computes only metrics supported by observed chat state and explicitly
 * supplied provider usage. Missing usage is represented as null, never zero.
 */
export function analyzeExecution(
  agents: Agent[],
  messages: ChatMessage[],
  usage: ModelUsage[] = [],
): ExecutionAnalytics {
  const assistant = messages.filter((message) => message.role === "assistant");
  const activeReplies = assistant.filter((message) =>
    ["queued", "responding", "waiting_for_input", "stopping"].includes(
      message.status,
    ),
  ).length;
  const completedReplies = assistant.filter(
    (message) => message.status === "completed",
  ).length;
  const failedReplies = assistant.filter(
    (message) => message.status === "failed",
  ).length;

  const hasUsage = usage.length > 0;
  const validUsage = usage.filter(
    (item) =>
      item.model.length > 0 &&
      [item.inputTokens, item.outputTokens, item.inputUsdPerMillion,
        item.outputUsdPerMillion].every(Number.isFinite) &&
      item.inputTokens >= 0 &&
      item.outputTokens >= 0 &&
      item.inputUsdPerMillion >= 0 &&
      item.outputUsdPerMillion >= 0,
  );

  const totalTokens = hasUsage
    ? validUsage.reduce(
        (sum, item) => sum + item.inputTokens + item.outputTokens,
        0,
      )
    : null;

  const estimatedCostUsd = hasUsage
    ? validUsage.reduce((sum, item) => {
        const cached = Math.min(
          Math.max(item.cachedInputTokens ?? 0, 0),
          item.inputTokens,
        );
        const uncached = item.inputTokens - cached;
        const cacheRate = item.cacheReadUsdPerMillion ??
          item.inputUsdPerMillion;
        return sum +
          (uncached * item.inputUsdPerMillion +
            cached * cacheRate +
            item.outputTokens * item.outputUsdPerMillion) /
            1_000_000;
      }, 0)
    : null;

  return {
    agents: agents.length,
    activeAgents: agents.filter((agent) =>
      ["working", "waiting_for_input"].includes(agent.status),
    ).length,
    messages: messages.length,
    activeReplies,
    completedReplies,
    failedReplies,
    totalTokens,
    estimatedCostUsd,
    costCoverage: !hasUsage
      ? "unavailable"
      : validUsage.length === usage.length
        ? "available"
        : "partial",
  };
}

/** Recommendations require evidence; no synthetic savings percentages. */
export function recommendOptimizations(
  usage: ModelUsage[],
): OptimizationRecommendation[] {
  const valid = usage.filter(
    (item) =>
      Number.isFinite(item.inputTokens) &&
      Number.isFinite(item.outputTokens) &&
      item.inputTokens >= 0 &&
      item.outputTokens >= 0,
  );
  if (!valid.length) return [];

  const recommendations: OptimizationRecommendation[] = [];
  const inputTokens = valid.reduce((sum, item) => sum + item.inputTokens, 0);
  const outputTokens = valid.reduce((sum, item) => sum + item.outputTokens, 0);
  const cachedTokens = valid.reduce(
    (sum, item) => sum + Math.min(item.cachedInputTokens ?? 0, item.inputTokens),
    0,
  );

  if (inputTokens >= 100_000 && cachedTokens / inputTokens < 0.1) {
    recommendations.push({
      id: "caching",
      title: "检查缓存命中率",
      detail: "输入 token 量较高且缓存读取占比较低；评估稳定上下文的缓存策略。",
      priority: "medium",
    });
  }

  if (outputTokens > inputTokens * 1.5 && outputTokens >= 50_000) {
    recommendations.push({
      id: "token-efficiency",
      title: "检查输出长度",
      detail: "输出 token 高于输入 token；检查提示词、最大输出长度和不必要的重复内容。",
      priority: "medium",
    });
  }

  const byModel = new Map<string, number>();
  for (const item of valid) {
    const cost =
      (item.inputTokens * item.inputUsdPerMillion +
        item.outputTokens * item.outputUsdPerMillion) /
      1_000_000;
    byModel.set(item.model, (byModel.get(item.model) ?? 0) + cost);
  }
  if (byModel.size > 1) {
    recommendations.push({
      id: "model-routing",
      title: "评估模型路由",
      detail: "存在多个模型的用量记录；按任务质量要求比较成本与效果后再调整路由。",
      priority: "low",
    });
  }

  return recommendations;
}
''', encoding="utf-8")
print(out)
