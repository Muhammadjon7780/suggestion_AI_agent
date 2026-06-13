import { api } from './client';
import type {
  Zapros, ZaprosCreate,
  Mashina, MashinaCreate,
  AgentTaklif,
  Summary, Latency, TopMashina,
} from '../types';

// ===== ZAPROSLAR =====

export const zaproslarApi = {
  list: (skip = 0, limit = 50) =>
    api.get<Zapros[]>('/zaproslar/', { params: { skip, limit } }).then(r => r.data),

  get: (id: number) =>
    api.get<Zapros>(`/zaproslar/${id}`).then(r => r.data),

  create: (data: ZaprosCreate, runAgent = true) =>
    api.post<Zapros>('/zaproslar/', data, { params: { run_agent: runAgent } }).then(r => r.data),

  update: (id: number, data: Partial<ZaprosCreate>) =>
    api.patch<Zapros>(`/zaproslar/${id}`, data).then(r => r.data),

  remove: (id: number) =>
    api.delete(`/zaproslar/${id}`),
};

// ===== MASHINALAR =====

export const mashinalarApi = {
  list: (status?: 'bosh' | 'band', skip = 0, limit = 200) =>
    api.get<Mashina[]>('/mashinalar/', { params: { status, skip, limit } }).then(r => r.data),

  get: (id: number) =>
    api.get<Mashina>(`/mashinalar/${id}`).then(r => r.data),

  create: (data: MashinaCreate) =>
    api.post<Mashina>('/mashinalar/', data).then(r => r.data),

  update: (id: number, data: Partial<MashinaCreate>) =>
    api.patch<Mashina>(`/mashinalar/${id}`, data).then(r => r.data),

  remove: (id: number) =>
    api.delete(`/mashinalar/${id}`),
};

// ===== TAKLIFLAR =====

export const takliflarApi = {
  list: (params: { zapros_id?: number; mashina_id?: number; skip?: number; limit?: number } = {}) =>
    api.get<AgentTaklif[]>('/takliflar/', { params }).then(r => r.data),
};

// ===== MONITORING =====

export const monitoringApi = {
  summary: () => api.get<Summary>('/monitoring/summary').then(r => r.data),
  latency: () => api.get<Latency>('/monitoring/latency').then(r => r.data),
  topMashinalar: (limit = 10) =>
    api.get<TopMashina[]>('/monitoring/top-mashinalar', { params: { limit } }).then(r => r.data),
};
