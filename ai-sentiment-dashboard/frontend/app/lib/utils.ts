import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatScore(score: number): string {
  return (score >= 0 ? "+" : "") + score.toFixed(2);
}

export function sentimentColor(sentiment: string): string {
  switch (sentiment) {
    case "positive": return "text-emerald-400";
    case "negative": return "text-red-400";
    default: return "text-gray-400";
  }
}

export function sentimentBg(sentiment: string): string {
  switch (sentiment) {
    case "positive": return "bg-emerald-500/20 border-emerald-500/30";
    case "negative": return "bg-red-500/20 border-red-500/30";
    default: return "bg-gray-500/20 border-gray-500/30";
  }
}
