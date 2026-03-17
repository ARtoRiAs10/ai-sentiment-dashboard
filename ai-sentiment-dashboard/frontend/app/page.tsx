"use client";
import { useEffect, useState, useCallback } from "react";
import { Activity, BarChart3, MessageSquare, TrendingUp, RefreshCw } from "lucide-react";
import { useLiveStream } from "./hooks/useLiveStream";
import { getOverview, getTimeSeries, getSourceBreakdown, getEmotionDistribution, getRecentComments } from "./api/client";
import { StatCard } from "./components/ui/StatCard";
import { LiveBadge } from "./components/ui/LiveBadge";
import { SentimentPieChart } from "./components/charts/SentimentPieChart";
import { TimeSeriesChart } from "./components/charts/TimeSeriesChart";
import { SourceBarChart } from "./components/charts/SourceBarChart";
import { EmotionRadarChart } from "./components/charts/EmotionRadarChart";
import { CommentAnalyzer } from "./components/dashboard/CommentAnalyzer";
import { CommentFeed } from "./components/dashboard/CommentFeed";
import { TrendsPanel } from "./components/dashboard/TrendsPanel";
import { BatchUploader } from "./components/dashboard/BatchUploader";
import {
  AnalyticsOverview, TimeSeriesPoint, SourceBreakdown,
  EmotionDistribution, Comment
} from "./types";
import { formatScore } from "./lib/utils";

type Tab = "overview" | "analyze" | "trends";

export default function Home() {
  const { event, connected } = useLiveStream();
  const [tab, setTab] = useState<Tab>("overview");
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [timeSeries, setTimeSeries] = useState<TimeSeriesPoint[]>([]);
  const [sources, setSources] = useState<SourceBreakdown[]>([]);
  const [emotions, setEmotions] = useState<EmotionDistribution>({});
  const [comments, setComments] = useState<Comment[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchAll = useCallback(async () => {
    try {
      const [ov, ts, src, em, coms] = await Promise.all([
        getOverview(),
        getTimeSeries(24),
        getSourceBreakdown(),
        getEmotionDistribution(),
        getRecentComments(30),
      ]);
      setOverview(ov);
      setTimeSeries(ts);
      setSources(src);
      setEmotions(em);
      setComments(coms);
    } catch (e) {
      console.error("Failed to fetch analytics", e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  // Merge live SSE updates into state
  useEffect(() => {
    if (!event) return;
    if (event.overview) setOverview(event.overview);
    if (event.sources) setSources(event.sources);
    if (event.recent_timeseries && event.recent_timeseries.length > 0) {
      setTimeSeries((prev) => {
        const merged = [...prev];
        for (const pt of event.recent_timeseries!) {
          const idx = merged.findIndex((p) => p.timestamp === pt.timestamp);
          if (idx >= 0) merged[idx] = pt;
          else merged.push(pt);
        }
        return merged.slice(-48);
      });
    }
  }, [event]);

  const handleAnalyzed = (c: Comment) => {
    setComments((prev) => [c, ...prev.slice(0, 49)]);
    fetchAll();
  };

  const handleBatchAnalyzed = (newComments: Comment[]) => {
    setComments((prev) => [...newComments, ...prev].slice(0, 100));
    fetchAll();
  };

  const TABS: { id: Tab; label: string; icon: React.ReactNode }[] = [
    { id: "overview", label: "Overview", icon: <BarChart3 className="h-4 w-4" /> },
    { id: "analyze", label: "Analyze", icon: <MessageSquare className="h-4 w-4" /> },
    { id: "trends", label: "Trends", icon: <TrendingUp className="h-4 w-4" /> },
  ];

  return (
    <main className="min-h-screen px-4 py-8 md:px-8">
      {/* Header */}
      <div className="mb-8 flex items-start justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Activity className="h-8 w-8 text-purple-400" />
            AI Sentiment Dashboard
          </h1>
          <p className="mt-1 text-gray-400 text-sm">
            Real-time sentiment analysis powered by OpenRouter
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={fetchAll}
            className="flex items-center gap-1.5 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-xs text-gray-400 hover:text-white transition-colors"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </button>
          <LiveBadge connected={connected} />
        </div>
      </div>

      {/* Tabs */}
      <div className="mb-6 flex gap-1 rounded-2xl border border-white/10 bg-white/5 p-1 w-fit">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium transition-all ${
              tab === t.id
                ? "bg-purple-600 text-white shadow-lg"
                : "text-gray-400 hover:text-white"
            }`}
          >
            {t.icon} {t.label}
          </button>
        ))}
      </div>

      {/* Overview Tab */}
      {tab === "overview" && (
        <div className="space-y-6">
          {/* Stat Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              title="Total Comments"
              value={loading ? "..." : (overview?.total_comments ?? 0).toLocaleString()}
              icon={<MessageSquare />}
              color="blue"
              subtitle="All analyzed"
            />
            <StatCard
              title="Positive"
              value={loading ? "..." : `${overview?.positive_pct ?? 0}%`}
              subtitle={`${overview?.positive_count ?? 0} comments`}
              color="green"
              icon={<span>😊</span>}
            />
            <StatCard
              title="Negative"
              value={loading ? "..." : `${overview?.negative_pct ?? 0}%`}
              subtitle={`${overview?.negative_count ?? 0} comments`}
              color="red"
              icon={<span>😞</span>}
            />
            <StatCard
              title="Avg Sentiment"
              value={loading ? "..." : formatScore(overview?.avg_sentiment_score ?? 0)}
              subtitle={`${Math.round((overview?.avg_confidence ?? 0) * 100)}% confidence`}
              color="purple"
              icon={<Activity />}
            />
          </div>

          {/* Charts row 1 */}
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <TimeSeriesChart data={timeSeries} />
            </div>
            {overview && <SentimentPieChart overview={overview} />}
          </div>

          {/* Charts row 2 */}
          <div className="grid gap-6 lg:grid-cols-2">
            <SourceBarChart data={sources} />
            <EmotionRadarChart emotions={emotions} />
          </div>

          {/* Comment Feed */}
          <CommentFeed comments={comments} />
        </div>
      )}

      {/* Analyze Tab */}
      {tab === "analyze" && (
        <div className="space-y-6 max-w-3xl">
          <CommentAnalyzer onAnalyzed={handleAnalyzed} />
          <BatchUploader onAnalyzed={handleBatchAnalyzed} />
          <CommentFeed comments={comments} />
        </div>
      )}

      {/* Trends Tab */}
      {tab === "trends" && (
        <div className="space-y-6 max-w-3xl">
          <TrendsPanel />
          {overview && (
            <div className="grid gap-4 sm:grid-cols-2">
              <SentimentPieChart overview={overview} />
              <EmotionRadarChart emotions={emotions} />
            </div>
          )}
        </div>
      )}
    </main>
  );
}
