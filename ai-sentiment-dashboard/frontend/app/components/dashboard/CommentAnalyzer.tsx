"use client";
import { useState } from "react";
import { Send, Loader2 } from "lucide-react";
import { analyzeSingle } from "../../api/client";
import { Comment, CommentInput, SourcePlatform } from "../../types";
import { cn, sentimentColor, sentimentBg, formatScore } from "../../lib/utils";

const SOURCES: SourcePlatform[] = ["twitter", "reddit", "youtube", "news", "custom"];

export function CommentAnalyzer({ onAnalyzed }: { onAnalyzed?: (c: Comment) => void }) {
  const [text, setText] = useState("");
  const [source, setSource] = useState<SourcePlatform>("custom");
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Comment | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const payload: CommentInput = { text: text.trim(), source, topic: topic || undefined };
      const res = await analyzeSingle(payload);
      setResult(res);
      onAnalyzed?.(res);
    } catch (e: any) {
      setError(e.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
      <h3 className="mb-4 text-sm font-semibold uppercase tracking-widest text-gray-400">
        Analyze Comment
      </h3>

      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Enter a comment to analyze sentiment..."
        className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white placeholder-gray-500 focus:border-purple-500/50 focus:outline-none focus:ring-1 focus:ring-purple-500/30 resize-none"
        rows={3}
      />

      <div className="mt-3 flex gap-3">
        <select
          value={source}
          onChange={(e) => setSource(e.target.value as SourcePlatform)}
          className="flex-1 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-gray-300 focus:outline-none"
        >
          {SOURCES.map((s) => (
            <option key={s} value={s} className="bg-gray-900">
              {s.charAt(0).toUpperCase() + s.slice(1)}
            </option>
          ))}
        </select>

        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Topic (optional)"
          className="flex-1 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-gray-300 placeholder-gray-500 focus:outline-none"
        />

        <button
          onClick={handleSubmit}
          disabled={loading || !text.trim()}
          className="flex items-center gap-2 rounded-xl bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-500 disabled:opacity-50 transition-colors"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          Analyze
        </button>
      </div>

      {error && (
        <div className="mt-3 rounded-xl bg-red-500/10 border border-red-500/20 px-4 py-3 text-sm text-red-400">
          {error}
        </div>
      )}

      {result && (
        <div className={cn("mt-4 rounded-xl border p-4", sentimentBg(result.sentiment || "neutral"))}>
          <div className="flex items-center justify-between mb-2">
            <span className={cn("text-lg font-bold capitalize", sentimentColor(result.sentiment || "neutral"))}>
              {result.sentiment}
            </span>
            <div className="flex gap-3 text-sm text-gray-400">
              <span>Score: <span className="text-white font-mono">{formatScore(result.sentiment_score || 0)}</span></span>
              <span>Confidence: <span className="text-white font-mono">{Math.round((result.confidence || 0) * 100)}%</span></span>
            </div>
          </div>
          {result.emotions && Object.keys(result.emotions).length > 0 && (
            <div className="flex flex-wrap gap-2 mt-2">
              {Object.entries(result.emotions)
                .filter(([, v]) => v > 0.05)
                .sort(([, a], [, b]) => b - a)
                .map(([k, v]) => (
                  <span key={k} className="rounded-full bg-white/10 px-2 py-0.5 text-xs text-gray-300">
                    {k} {Math.round(v * 100)}%
                  </span>
                ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
