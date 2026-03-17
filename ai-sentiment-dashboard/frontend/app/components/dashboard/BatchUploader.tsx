"use client";
import { useState } from "react";
import { Upload, Loader2, CheckCircle } from "lucide-react";
import { analyzeBatch } from "../../api/client";
import { Comment, CommentInput, SourcePlatform } from "../../types";

const SAMPLE_COMMENTS = [
  "This product is absolutely amazing! Best purchase I've made.",
  "Terrible experience, the service was awful and staff was rude.",
  "It's okay, nothing special but gets the job done.",
  "Exceeded all my expectations, highly recommend!",
  "Very disappointed with the quality, won't buy again.",
  "Neutral opinion, has pros and cons.",
  "Outstanding performance and great value for money!",
  "The worst product I've ever used. Complete waste of money.",
];

export function BatchUploader({ onAnalyzed }: { onAnalyzed?: (comments: Comment[]) => void }) {
  const [rawText, setRawText] = useState("");
  const [source, setSource] = useState<SourcePlatform>("custom");
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{ total: number; positive: number; negative: number; neutral: number } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleBatch = async () => {
    const lines = rawText.split("\n").map((l) => l.trim()).filter(Boolean);
    if (lines.length === 0) return;
    setLoading(true);
    setError(null);
    try {
      const comments: CommentInput[] = lines.slice(0, 100).map((text) => ({
        text, source, topic: topic || undefined,
      }));
      const results = await analyzeBatch(comments);
      const pos = results.filter((r) => r.sentiment === "positive").length;
      const neg = results.filter((r) => r.sentiment === "negative").length;
      const neu = results.filter((r) => r.sentiment === "neutral").length;
      setResult({ total: results.length, positive: pos, negative: neg, neutral: neu });
      onAnalyzed?.(results);
    } catch (e: any) {
      setError(e.message || "Batch analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const loadSamples = () => {
    setRawText(SAMPLE_COMMENTS.join("\n"));
    setTopic("product-reviews");
    setSource("custom");
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold uppercase tracking-widest text-gray-400 flex items-center gap-2">
          <Upload className="h-4 w-4" /> Batch Analyzer
        </h3>
        <button
          onClick={loadSamples}
          className="text-xs text-purple-400 hover:text-purple-300 transition-colors"
        >
          Load samples →
        </button>
      </div>

      <textarea
        value={rawText}
        onChange={(e) => setRawText(e.target.value)}
        placeholder={"Enter one comment per line (max 100)...\n\nExample:\nI love this product!\nThis is terrible.\nIt's okay I guess."}
        className="w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white placeholder-gray-600 focus:border-purple-500/50 focus:outline-none resize-none font-mono"
        rows={6}
      />

      <div className="mt-3 flex gap-3">
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Topic (optional)"
          className="flex-1 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-gray-300 placeholder-gray-500 focus:outline-none"
        />
        <button
          onClick={handleBatch}
          disabled={loading || !rawText.trim()}
          className="flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50 transition-colors"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
          Analyze Batch
        </button>
      </div>

      {error && (
        <div className="mt-3 rounded-xl bg-red-500/10 border border-red-500/20 px-4 py-3 text-sm text-red-400">
          {error}
        </div>
      )}

      {result && (
        <div className="mt-4 flex items-center gap-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 px-4 py-3">
          <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0" />
          <span className="text-sm text-gray-300">
            Analyzed <span className="font-bold text-white">{result.total}</span> comments —{" "}
            <span className="text-emerald-400">{result.positive} positive</span>,{" "}
            <span className="text-red-400">{result.negative} negative</span>,{" "}
            <span className="text-gray-400">{result.neutral} neutral</span>
          </span>
        </div>
      )}
    </div>
  );
}
