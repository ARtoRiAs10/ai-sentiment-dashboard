export type SentimentLabel = "positive" | "negative" | "neutral";

export type SourcePlatform = "twitter" | "reddit" | "youtube" | "news" | "custom";

export interface Comment {
  id: number;
  text: string;
  source: SourcePlatform;
  author?: string;
  topic?: string;
  sentiment?: SentimentLabel;
  sentiment_score?: number;
  confidence?: number;
  emotions?: Record<string, number>;
  created_at: string;
  analyzed_at?: string;
}

export interface CommentInput {
  text: string;
  source: SourcePlatform;
  author?: string;
  topic?: string;
}

export interface AnalyticsOverview {
  total_comments: number;
  positive_count: number;
  negative_count: number;
  neutral_count: number;
  positive_pct: number;
  negative_pct: number;
  neutral_pct: number;
  avg_sentiment_score: number;
  avg_confidence: number;
}

export interface TimeSeriesPoint {
  timestamp: string;
  positive: number;
  negative: number;
  neutral: number;
  avg_score: number;
}

export interface SourceBreakdown {
  source: string;
  positive: number;
  negative: number;
  neutral: number;
  total: number;
}

export interface EmotionDistribution {
  [key: string]: number;
}

export interface TopTopic {
  topic: string;
  count: number;
  avg_score: number;
}

export interface Trend {
  id: number;
  topic: string;
  summary?: string;
  keywords?: string[];
  sentiment_avg?: number;
  positive_pct?: number;
  negative_pct?: number;
  neutral_pct?: number;
  comment_count: number;
  source?: string;
  created_at: string;
}

export interface LiveEvent {
  type: string;
  timestamp: string;
  overview?: AnalyticsOverview;
  recent_timeseries?: TimeSeriesPoint[];
  sources?: SourceBreakdown[];
}
