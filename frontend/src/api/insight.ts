import apiClient from './client';
import type { InsightRequest, InsightResponse, InsightStatsResponse } from '../types';

export async function getInsightReport(req: InsightRequest): Promise<InsightResponse> {
  const res = await apiClient.post('/insight/report', req);
  return res.data;
}

export async function getInsightStats(city: string, period = 'week'): Promise<InsightStatsResponse> {
  const res = await apiClient.get('/insight/stats', { params: { city, period } });
  return res.data;
}
