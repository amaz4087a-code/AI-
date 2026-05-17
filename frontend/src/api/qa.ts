import apiClient from './client';
import type { QARequest, QAResponse } from '../types';

export async function askQuestion(req: QARequest): Promise<QAResponse> {
  const res = await apiClient.post('/qa/ask', req);
  return res.data;
}
