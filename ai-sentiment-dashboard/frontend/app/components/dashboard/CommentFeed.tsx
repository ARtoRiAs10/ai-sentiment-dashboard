"use client";
import { Comment } from "../../types";
import { cn, sentimentColor, sentimentBg, formatScore } from "../../lib/utils";
import { format } from "date-fns";

const SOURCE_ICONS: Record<string, string> = {
  twitter: "🐦",
  reddit: "🤖",
  youtube: "▶️",
  news: "📰",
  custom: "💬",
};

export function CommentFeed({ comments }: { comments: Comment[] }) {
  if (comments.length === 0) {
    return (
      <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-widest text-gray-400">
          Recent Comments
        </h3>
        <div className="flex items-center justify-center h-32 text-gray-500 text-sm">
          No comments analyzed yet. Use the analyzer above to get started.
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
      <h3 className="mb-4 text-sm font-semibold uppercase tracking-widest text-gray-400">
        Recent Comments
      </h3>
      <div className="space-y-3 max-h-96 overflow-y-auto pr-1">
        {comments.map((c) => (
          <div
            key={c.id}
            className={cn(
              "rounded-xl border p-3 text-sm transition-all",
              sentimentBg(c.sentiment || "neutral")
            )}
          >
            <div className="flex items-start justify-between gap-2">
              <p className="text-gray-200 line-clamp-2 flex-1">{c.text}</p>
              <span className={cn("font-bold capitalize shrink-0 text-xs", sentimentColor(c.sentiment || "neutral"))}>
                {c.sentiment}
              </span>
            </div>
            <div className="mt-2 flex items-center gap-3 text-xs text-gray-500">
              <span>{SOURCE_ICONS[c.source] ?? "💬"} {c.source}</span>
              {c.topic && <span>#{c.topic}</span>}
              <span>Score: <span className="font-mono text-gray-400">{formatScore(c.sentiment_score || 0)}</span></span>
              <span className="ml-auto">
                {(() => {
                  try { return format(new Date(c.created_at), "HH:mm:ss"); }
                  catch { return ""; }
                })()}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
