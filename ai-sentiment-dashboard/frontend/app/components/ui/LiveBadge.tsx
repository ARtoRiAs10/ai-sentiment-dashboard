"use client";
import { cn } from "../../lib/utils";

export function LiveBadge({ connected }: { connected: boolean }) {
  return (
    <div
      className={cn(
        "flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold border",
        connected
          ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
          : "bg-red-500/10 border-red-500/30 text-red-400"
      )}
    >
      <span
        className={cn(
          "h-2 w-2 rounded-full",
          connected ? "bg-emerald-400 animate-pulse-dot" : "bg-red-400"
        )}
      />
      {connected ? "LIVE" : "OFFLINE"}
    </div>
  );
}
