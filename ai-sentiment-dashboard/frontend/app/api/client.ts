import {
  Comment,
  CommentInput,
  AnalyticsOverview,
  TimeSeriesPoint,
  SourceBreakdown,
  EmotionDistribution,
  TopTopic,
  Trend,
} from "../types";

const BASE = "/api";

async function fetchJSON<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API error ${res.status}: ${err}`);
  }
  return res.json();
}

// ── Sentiment ─────────────────────────────────────────────────
export const analyzeSingle = (comment: CommentInput): Promise<Comment> =>
  fetchJSON("/sentiment/analyze", {
    method: "POST",
    body: JSON.stringify(comment),
  });

export const analyzeBatch = (comments: CommentInput[]): Promise<Comment[]> =>
  fetchJSON("/sentiment/analyze/batch", {
    method: "POST",
    body: JSON.stringify({ comments }),
  });

export const getRecentComments = (
  limit = 50,
  topic?: string,
  source?: string
): Promise<Comment[]> => {
  const params = new URLSearchParams({ limit: String(limit) });
  if (topic) params.set("topic", topic);
  if (source) params.set("source", source);
  return fetchJSON(`/sentiment/recent?${params}`);
};

// ── Analytics ─────────────────────────────────────────────────
export const getOverview = (topic?: string): Promise<AnalyticsOverview> => {
  const params = topic ? `?topic=${encodeURIComponent(topic)}` : "";
  return fetchJSON(`/analytics/overview${params}`);
};

export const getTimeSeries = (
  hours = 24,
  topic?: string
): Promise<TimeSeriesPoint[]> => {
  const params = new URLSearchParams({ hours: String(hours) });
  if (topic) params.set("topic", topic);
  return fetchJSON(`/analytics/timeseries?${params}`);
};

export const getSourceBreakdown = (): Promise<SourceBreakdown[]> =>
  fetchJSON("/analytics/sources");

export const getEmotionDistribution = (): Promise<EmotionDistribution> =>
  fetchJSON("/analytics/emotions");

export const getTopTopics = (limit = 10): Promise<TopTopic[]> =>
  fetchJSON(`/analytics/topics?limit=${limit}`);

// ── Trends ─────────────────────────────────────────────────────
export const generateTrend = (topic: string, source?: string): Promise<Trend> => {
  const params = new URLSearchParams({ topic });
  if (source) params.set("source", source);
  return fetchJSON(`/trends/generate?${params}`, { method: "POST" });
};

export const getTrends = (limit = 20): Promise<Trend[]> =>
  fetchJSON(`/trends/?limit=${limit}`);
