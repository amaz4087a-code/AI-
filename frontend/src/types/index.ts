/** 前端类型定义 */

export interface WeatherData {
  id?: number;
  city: string;
  province: string;
  date: string;
  max_temp: string;
  min_temp: string;
  weather: string;
  wind_dir: string;
  wind_level: string;
  source_url?: string;
}

export interface DressingRequest {
  city: string;
  date?: string;
  sensitivity: string;
  gender?: string;
  activity: string;
}

export interface DressingResponse {
  upper: string;
  outer: string;
  lower: string;
  shoes: string;
  accessory: string;
  summary: string;
  tips: string[];
}

export interface QARequest {
  question: string;
  stream?: boolean;
}

export interface QAResponse {
  answer: string;
  city: string;
  date: string;
  data_source: string;
}

export interface InsightRequest {
  city: string;
  period: string;
  start_date?: string;
  end_date?: string;
}

export interface InsightResponse {
  city: string;
  period: string;
  report: string;
  stats: Record<string, unknown>;
}

export interface InsightStatsResponse {
  city: string;
  stats: {
    days_count: number;
    avg_max_temp: number | null;
    avg_min_temp: number | null;
    avg_temp_range: number | null;
    max_temp_record: { value: number; date: string } | null;
    min_temp_record: { value: number; date: string } | null;
    temp_trend: string;
    dominant_weather: string;
    weather_distribution: Record<string, number>;
    abnormal_days: Array<{ date: string; reason: string }>;
  };
  records: WeatherData[];
}

export interface UsageResponse {
  date: string;
  total_tokens: number;
  prompt_tokens: number;
  completion_tokens: number;
  cost_estimated: number;
  by_feature: Record<string, { prompt_tokens: number; completion_tokens: number }>;
}

export interface ApiResponse<T> {
  city?: string;
  data?: T;
  message?: string;
}
