"use client";
import { cn } from "../../lib/utils";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: React.ReactNode;
  trend?: "up" | "down" | "neutral";
  color?: "green" | "red" | "gray" | "blue" | "purple";
  className?: string;
}

const colorMap = {
  green: "from-emerald-500/20 to-emerald-600/5 border-emerald-500/20",
  red: "from-red-500/20 to-red-600/5 border-red-500/20",
  gray: "from-gray-500/20 to-gray-600/5 border-gray-500/20",
  blue: "from-blue-500/20 to-blue-600/5 border-blue-500/20",
  purple: "from-purple-500/20 to-purple-600/5 border-purple-500/20",
};

const iconColorMap = {
  green: "text-emerald-400",
  red: "text-red-400",
  gray: "text-gray-400",
  blue: "text-blue-400",
  purple: "text-purple-400",
};

export function StatCard({
  title, value, subtitle, icon, color = "blue", className,
}: StatCardProps) {
  return (
    <div
      className={cn(
        "rounded-2xl border bg-gradient-to-br p-5 backdrop-blur-sm",
        colorMap[color],
        className
      )}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-400">{title}</p>
          <p className="mt-1 text-3xl font-bold text-white">{value}</p>
          {subtitle && (
            <p className="mt-1 text-sm text-gray-500">{subtitle}</p>
          )}
        </div>
        {icon && (
          <div className={cn("text-2xl", iconColorMap[color])}>{icon}</div>
        )}
      </div>
    </div>
  );
}
