export interface Zapros {
  id: number;
  yuk_ortish_joyi: string;
  yuk_tushirish_joyi: string;
  yuklash_sanasi: string;
  created_at: string;
  updated_at?: string;
}

export interface ZaprosCreate {
  yuk_ortish_joyi: string;
  yuk_tushirish_joyi: string;
  yuklash_sanasi: string;
}

export interface Mashina {
  id: number;
  mashina_raqami: string;
  joriy_lokatsiya: string;
  latitude: number | null;
  longitude: number | null;
  status: 'bosh' | 'band';
  created_at: string;
  updated_at?: string;
}

export interface MashinaCreate {
  mashina_raqami: string;
  joriy_lokatsiya: string;
  latitude?: number | null;
  longitude?: number | null;
  status?: 'bosh' | 'band';
}

export interface AgentTaklif {
  id: number;
  zapros_id: number;
  mashina_id: number;
  zapros_yaratilgan_vaqti: string;
  agent_taklif_bergan_vaqti: string;
  rank: number;
  masofa_km: number | null;
  created_at: string;
}

export interface Summary {
  zaproslar_jami: number;
  mashinalar_jami: number;
  mashinalar_bosh: number;
  takliflar_jami: number;
  matched_zaproslar: number;
  unmatched_zaproslar: number;
}

export interface Latency {
  count: number;
  min_sec: number | null;
  max_sec: number | null;
  avg_sec: number | null;
}

export interface TopMashina {
  mashina_raqami: string;
  taklif_soni: number;
}
