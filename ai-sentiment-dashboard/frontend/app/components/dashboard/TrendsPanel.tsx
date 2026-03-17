"use client";
import { useState } from "react";
import { Sparkles, Loader2, TrendingUp } from "lucide-react";
import { generateTrend, getTrends } from "../../api/client";
import { Trend } from "../../types";

function TrendCard({ trend }: { trend: Trend }) {
  const scoreColor =
    (trend.sentiment_avg ?? 0) > 0.1
      ? "text-emerald-400"
      : (trend.sentiment_avg ?? 0) < -0.1
      ? "text-red-400"
      : "text-gray-400";

  return (
    <div className="rounded-xl border border-white/10 bg-white/5 p-4">
      <div className="flex items-start justify-between gap-2 mb-2">
        <h4 className="font-semibold text-white">{trend.topic}</h4>
        <span className={`text-sm font-mono font-bold ${scoreColor}`}>
          {(trend.sentiment_avg ?? 0) >= 0 ? "+" : ""}
          {(trend.sentiment_avg ?? 0).toFixed(2)}
        </span>
      </div>
      {trend.summary && (
        <p className="text-sm text-gray-400 leading-relaxed mb-3">{trend.summary}</p>
      )}
      <div className="flex gap-3 text-xs mb-3">
        <span className="text-emerald-400">▲ {trend.positive_pct?.toFixed(0)}%</span>
        <span className="text-red-400">▼ {trend.negative_pct?.toFixed(0)}%</span>
        <span className="text-gray-400">● {trend.neutral_pct?.toFixed(0)}%</span>
        <span className="ml-auto text-gray-500">{trend.comment_count} comments</span>
      </div>
      {trend.keywords && trend.keywords.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {trend.keywords.map((k) => (
            <span key={k} className="rounded-full bg-purple-500/15 border border-purple-500/20 px-2 py-0.5 text-xs text-purple-300">
              {k}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

export function TrendsPanel() {
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [trends, setTrends] = useState<Trend[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [fetched, setFetched] = useState(false);

  const handleGenerate = async () => {
    if (!topic.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const trend = await generateTrend(topic.trim());
      setTrends((prev) => [trend, ...prev]);
      setTopic("");
    } catch (e: any) {
      setError(e.message || "Failed to generate trend");
    } finally {
      setLoading(false);
    }
  };

  const handleLoadAll = async () => {
    setLoading(true);
    try {
      const all = await getTrends();
      setTrends(all);
      setFetched(true);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold uppercase tracking-widest text-gray-400 flex items-center gap-2">
          <TrendingUp className="h-4 w-4" /> AI Trend Analysis
        </h3>
        {!fetched && (
          <button
            onClick={handleLoadAll}
            className="text-xs text-purple-400 hover:text-purple-300 transition-colors"
          >
            Load existing →
          </button>
        )}
      </div>

      <div className="flex gap-3 mb-4">
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleGenerate()}
          placeholder="Enter topic to analyze (e.g. 'AI', 'climate')"
          className="flex-1 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-gray-300 placeholder-gray-500 focus:outline-none focus:border-purple-500/50"
        />
        <button
          onClick={handleGenerate}
          disabled={loading || !topic.trim()}
          className="flex items-center gap-2 rounded-xl bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-500 disabled:opacity-50 transition-colors"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          Generate
        </button>
      </div>

      {error && (
        <div className="mb-3 rounded-xl bg-red-500/10 border border-red-500/20 px-4 py-3 text-sm text-red-400">
          {error}
        </div>
      )}

      <div className="space-y-3 max-h-96 overflow-y-auto pr-1">
        {trends.length === 0 ? (
          <p className="text-center text-gray-500 text-sm py-6">
            Generate a trend summary by entering a topic above.
          </p>
        ) : (
          trends.map((t) => <TrendCard key={t.id} trend={t} />)
        )}
      </div>
    </div>
  );
}
