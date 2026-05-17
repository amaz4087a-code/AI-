import apiClient from './client';
import type { DressingRequest, DressingResponse } from '../types';

export async function getDressingAdvise(req: DressingRequest): Promise<DressingResponse> {
  const res = await apiClient.post('/dressing/advise', req);
  return res.data;
}
